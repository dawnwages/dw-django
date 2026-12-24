"""Publish Markdown posts from posts/ as blog entries.

Each file in posts/ is one post: a frontmatter block between `---` lines, then
the body in Markdown. Frontmatter keys are `key: value` lines:

    ---
    title: Human-in-the-Loop Isn't Enough
    slug: human-in-the-loop-isnt-enough
    date: 2026-10-17
    tags: AI, Agents, Domain-Driven Design
    excerpt: One or two sentences for listings and link previews.
    ---

The body becomes the entry's content StreamField: `## ` lines become section
headings (so the post gets an "On this page" menu), fenced code becomes code
blocks, and everything between them becomes prose.

Images live beside the posts, and paths are relative to posts/. They're uploaded
to Wagtail when the post is published:

    header: images/my-post/title-card.jpg         (frontmatter, header image)
    header_alt: What the header image shows       (frontmatter)
    ![Alt text](images/my-post/photo.jpg "Optional caption")   (on its own line)

A ```raw-html fence passes its contents through as a Raw HTML block.

Runs in the Heroku release phase after migrate. A post that already exists is
left alone, so edits made in the Wagtail admin are never overwritten; pass
--update to push a file's content over the live page.
"""

import datetime
import json
import re
from pathlib import Path

import markdown
from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from puput.models import BlogPage, EntryPage
from wagtail.images import get_image_model

POSTS_DIR = Path(settings.BASE_DIR) / "posts"
FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n(.*)\Z", re.DOTALL)

FIGURE = re.compile(r'\A!\[(?P<alt>[^\]]*)\]\((?P<src>\S+?)(?:\s+"(?P<caption>.*)")?\)\s*\Z')


def parse_post(text):
    match = FRONTMATTER.match(text.replace("\r\n", "\n").lstrip("﻿"))
    if not match:
        raise ValueError("no frontmatter: the file must open with a '---' block")
    meta = {}
    for line in match.group(1).splitlines():
        if line.strip():
            key, _, value = line.partition(":")
            meta[key.strip().lower()] = value.strip()
    if not meta.get("title"):
        raise ValueError("frontmatter needs a title")
    meta["slug"] = meta.get("slug") or slugify(meta["title"])
    meta["tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    return meta, match.group(2).strip()


def image_path(folder, src):
    """Resolve an image path from a post, and refuse anything outside the posts folder."""
    root = folder.resolve()
    path = (root / src).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"image not found: {src}")
    return path


def upload_image(path, title):
    with path.open("rb") as handle:
        return get_image_model().objects.create(title=title[:255], file=File(handle, name=path.name))


def body_to_blocks(body, add_image=None):
    """Turn a Markdown body into StreamField data. add_image(src, alt) returns an image id."""
    blocks, prose, lines, i = [], [], body.split("\n"), 0

    def flush():
        text = "\n".join(prose).strip()
        if text:
            blocks.append({"type": "prose", "value": markdown.markdown(text)})
        prose.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            flush()
            blocks.append(
                {"type": "section_heading", "value": {"text": line[3:].strip(), "level": "h2", "anchor": ""}}
            )
        elif figure := FIGURE.match(line):
            flush()
            caption = figure["caption"] or ""
            blocks.append(
                {
                    "type": "figure",
                    "value": {
                        "image": add_image(figure["src"], figure["alt"]),
                        "alt_text": figure["alt"][:255],
                        "caption": markdown.markdown(caption) if caption else "",
                        "credit": "",
                        "width": "content",
                    },
                }
            )
        elif line.startswith("```"):
            flush()
            language = line[3:].strip() or "none"
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            if language == "raw-html":
                blocks.append({"type": "html", "value": "\n".join(code)})
                i += 1
                continue
            blocks.append(
                {
                    "type": "tech_code",
                    "value": {
                        "filename": "",
                        "language": language,
                        "code": "\n".join(code),
                        "highlight_lines": "",
                        "show_diff": False,
                        "line_numbers": False,
                        "caption": "",
                    },
                }
            )
        else:
            prose.append(line)
        i += 1
    flush()
    return blocks


def post_date(value):
    if not value:
        return timezone.now()
    day = datetime.date.fromisoformat(value)
    return timezone.make_aware(datetime.datetime(day.year, day.month, day.day, 9, 0))


class Command(BaseCommand):
    help = "Publish the Markdown posts in posts/ as blog entries. Existing posts are skipped unless --update."

    def add_arguments(self, parser):
        parser.add_argument("--update", action="store_true", help="Overwrite posts that already exist")
        parser.add_argument("--dry-run", action="store_true", help="Show what would happen without saving")
        parser.add_argument("--dir", default=str(POSTS_DIR), help="Folder of Markdown posts")

    def handle(self, *args, update, dry_run, dir, **options):
        folder = Path(dir)
        files = sorted(folder.glob("*.md"))
        if not files:
            self.stdout.write(f"No posts in {folder}.")
            return

        blog = BlogPage.objects.live().first()
        if blog is None:
            raise CommandError("No live blog page to publish under.")

        for path in files:
            try:
                meta, body = parse_post(path.read_text(encoding="utf-8"))
            except ValueError as exc:
                raise CommandError(f"{path.name}: {exc}")

            existing = EntryPage.objects.child_of(blog).filter(slug=meta["slug"]).first()
            if existing and not update:
                self.stdout.write(f"Skipped {meta['slug']} (already exists)")
                continue

            # Check every image before touching the database or storage.
            sources = []

            def check(src, alt):
                sources.append(image_path(folder, src))

            try:
                blocks = body_to_blocks(body, check)
                header = image_path(folder, meta["header"]) if meta.get("header") else None
            except ValueError as exc:
                raise CommandError(f"{path.name}: {exc}")

            action = "Updated" if existing else "Published"
            if dry_run:
                self.stdout.write(
                    f"Would publish {meta['slug']}: {len(blocks)} blocks, "
                    f"{len(sources) + bool(header)} images, tags {meta['tags']}"
                )
                continue

            self.publish(blog, existing, meta, body, folder, header)
            self.stdout.write(self.style.SUCCESS(f"{action} {meta['title']}"))

    @transaction.atomic
    def publish(self, blog, existing, meta, body, folder, header):
        blocks = body_to_blocks(body, lambda src, alt: upload_image(image_path(folder, src), alt or src).pk)
        if existing:
            page = existing.specific.get_latest_revision_as_object()
        else:
            page = EntryPage(
                title=meta["title"],
                slug=meta["slug"],
                date=post_date(meta.get("date")),
                content=json.dumps(blocks),
                live=False,
            )
            blog.add_child(instance=page)
            page = EntryPage.objects.get(pk=page.pk)

        page.title = meta["title"]
        page.excerpt = f"<p>{meta['excerpt']}</p>" if meta.get("excerpt") else ""
        page.body = ""
        if header:
            page.header_image = upload_image(header, meta.get("header_alt") or meta["title"])
        page.content = json.dumps(blocks)
        page.tags.clear()
        page.tags.add(*meta["tags"])
        page.save_revision(log_action=True).publish()
