import math
import re

from django.db import models
from django.utils.html import strip_tags
from django.utils.translation import gettext as _

from modelcluster.fields import ParentalKey
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase

from puput.abstracts import EntryAbstract, BlogAbstract
# from puput.utils import get_image_model_path

from wagtail.admin.panels import FieldPanel, MultiFieldPanel, PageChooserPanel, InlinePanel 
from wagtail.contrib.table_block.blocks import TableBlock
from wagtail import blocks
from wagtail.models import Page
from wagtail.fields import RichTextField, StreamField
# from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.images.blocks import ImageChooserBlock

from portfolio import blocks as dwblocks
from portfolio.tech_blocks import TECH_BLOCKS
from home import blocks as dblocks

class PortfolioTag(TaggedItemBase):
    content_object = ParentalKey(
        'PortfolioEntry',
        related_name='tagged_items',
        on_delete=models.CASCADE,
    )


class PortfolioIndexPage(Page):
    intro = RichTextField(blank=True)
    content_panels = [
        FieldPanel('intro'),
        FieldPanel('title'),
    ]
    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        all_posts = PortfolioEntry.objects.child_of(self).live().order_by('-start_date', 'end_date')

        tag = request.GET.get('tag')
        # print(all_posts)
        if tag:
            all_posts = all_posts.filter(tags__name=tag)
        context["posts"] = all_posts
        context["tag"] = tag
        return context


class PortfolioEntry(Page):
    # Options of employment
    FTE = 'FTE'
    CLIENT = 'CLIENT'
    TALK = 'CONFERENCE TALK'
    PROJECT_CHOICES = [
        ('FTE', 'Full Time Engineer'),
        ('CLIENT', 'Client'),
        ('TALK', 'Conference Talk')
    ]
    start_date = models.DateTimeField(blank=True, null=True)
    end_date = models.DateTimeField(blank=True, null=True)
    current = models.BooleanField(default=False)
    is_case_study = models.BooleanField(default=False)
    client_logo = models.ForeignKey(
        'wagtailimages.Image',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    promote_client_logo = models.ForeignKey(
        'wagtailimages.Image',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    client_name = models.CharField(max_length=255)
    client_pos = models.CharField(max_length=255)
    client_link = models.URLField(max_length=255, blank=True)
    project_link = models.URLField(max_length=255, blank=True)
    source_link = models.URLField(max_length=255, blank=True)
    client_type = models.CharField(max_length=10, choices=PROJECT_CHOICES, default=FTE)
    client_body = RichTextField(blank=True)
    tags = ClusterTaggableManager(through=PortfolioTag, blank=True)

    search_fields = Page.search_fields + [
        FieldPanel('current'),
        FieldPanel('client_body', classname="full"),
    ]

    content_panels = Page.content_panels + [
        MultiFieldPanel([
            FieldPanel('start_date'),
            FieldPanel('end_date'),
            FieldPanel('current'),
            FieldPanel('tags'),
            FieldPanel('is_case_study'),
        ], heading="Porfolio Info"),
        FieldPanel('client_name'),
        FieldPanel('client_pos'),
        FieldPanel('client_link'),
        FieldPanel('project_link'),
        FieldPanel('source_link'),
        FieldPanel('client_type'),
        FieldPanel('client_body'),
        FieldPanel('client_logo'),
    ]

    promote_panels = [
        MultiFieldPanel(Page.promote_panels, "Common page configuration"),
        FieldPanel('promote_client_logo'),
    ]

    parent_page_types = ['portfolio.PortfolioIndexPage']
    subpage_types = []


class DWEntryAbstract(EntryAbstract):
    this_week = models.BooleanField(default=False)
    content = StreamField(
        [
            ("heading", dwblocks.HeadingBlock(class_name="full")),
            ("subheading", blocks.CharBlock(class_name="full")),
            ("paragraph", blocks.RichTextBlock()),
            ("html", blocks.RawHTMLBlock(icon="code", label="Raw HTML")),
            ("image", ImageChooserBlock()),
            ("text_with_heading", dwblocks.TextWithHeadingBlock(class_name="full")),
            ("text_with_heading_and_right_image", dwblocks.TextWithHeadingWithRightImageBlock(class_name="full")),
            ("text_with_heading_and_left_image", dwblocks.TextWithHeadingWithLeftImageBlock(class_name="full")),
            ("right_image_left_text", dwblocks.RightImageLeftTextBlock(class_name="full")),
            ("left_image_right_text", dwblocks.LeftImageRightTextBlock(class_name="full")),
            ("left_quote_right_image", dwblocks.QuoteLeftImageBlock(class_name="full")),
            ("video_embed", dwblocks.LiteYoutubeEmbed(class_name="full")),
            ("table", TableBlock(class_name="full")),
            ("code_block", dblocks.CodeBlock(class_name="full")),
            *TECH_BLOCKS,
        ],
        blank=True,
        null=True,
        use_json_field=True,
    )

    def clean(self):
        # puput insists on a body or a Markdown body. Posts here can live
        # entirely in the content StreamField, so accept that too.
        if self.body or self.markdown_body or not self.content:
            super().clean()
        else:
            super(EntryAbstract, self).clean()

    # Average adult reading speed for technical prose; code slows readers down,
    # so this is deliberately on the low side.
    WORDS_PER_MINUTE = 200

    @property
    def table_of_contents(self):
        """Section headings in the content StreamField, in page order."""
        return [
            {"text": block.value["text"], "level": block.value["level"], "anchor": block.value.anchor()}
            for block in self.content or []
            if block.block_type == "section_heading"
        ]

    @property
    def reading_time(self):
        """Estimated minutes to read the body and content."""
        words = len(strip_tags(self.body or "").split())
        for block in self.content or []:
            if block.block_type == "html":
                # Raw HTML isn't searchable content, but people still read it.
                words += len(strip_tags(re.sub(r"(?s)<style.*?</style>", "", block.value)).split())
                continue
            for text in block.block.get_searchable_content(block.value):
                words += len(strip_tags(str(text)).split())
        return max(1, math.ceil(words / self.WORDS_PER_MINUTE))

    content_panels = [
        MultiFieldPanel(
            [   
                FieldPanel('this_week'),
                FieldPanel('title', classname="title"),
                FieldPanel('header_image'),
                FieldPanel('body', classname="full"),
                FieldPanel("content"),
                FieldPanel('excerpt', classname="full"),
            ],
            heading=_("Content")
        ),
        MultiFieldPanel(
            [
                FieldPanel('tags'),
                InlinePanel('entry_categories', label=_("Categories")),
                InlinePanel(
                    'related_entrypage_from',
                    label=_("Related Entries"),
                    panels=[PageChooserPanel('entrypage_to')]
                ),
            ],
            heading=_("Page Metadata")),
    ]

    class Meta:
        abstract = True