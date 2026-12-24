aaaa bbbb

In [my PyCon US recap](https://dawnwages.info/bajoran-engineer/2026/05/27/pycon-us-26/) back in May, I asked how our trusted software foundations (the PSF, the Linux Foundation, NumFOCUS, CNCF) were going to respond to AI. I didn’t have an answer. I still don’t have the whole thing, but in October I started working at one of them.

## PyCon US and OpenSSF

PyCon US was in Long Beach this year, and the hallway track felt anxious. There was a lot of worry about layoffs and about AI. The advice I kept coming back to was boring (in a good way): pin your dependencies, audit your packages, and treat security like a practice you keep up with.

I also ran a panel with Jonathan Dekhtiar and Michael Droettboom about how the scientific Python community and core Python development can work together better. We say “the Python community” like it’s one group of people, and it’s really a lot of smaller communities that depend on each other and don’t talk as much as they should.

Before I left Anaconda I was getting more involved with OpenSSF too, which is the Linux Foundation’s open source security effort. Between that and the panel, I kept landing on the same questions. Who decides what we trust? Who gets a say, and how does everybody else hear about it?

I left Anaconda in August. This is some of the crew at our booth in Long Beach.

## Governance has been exciting

In October I started at the Agentic AI Foundation (AAIF) as a Senior Technical Program Manager. AAIF is part of the Linux Foundation, and it’s where projects like MCP, goose and AGENTS.md live. It’s growing really fast. It launched in December 2025, [had 305 member organizations by October](https://www.linuxfoundation.org/press/agentic-ai-foundation-surpasses-300-members-in-less-than-one-year), and Jim Zemlin (he runs the Linux Foundation) has called it [the fastest-growing foundation in LF history](https://hosted-files.sched.co/osselcna2026/8f/Jim%20Zemlin%20Keynote.pdf).

It’s the same work I’ve been doing in Python for years, at a new level of ecosystem abstraction. It used to be packages and maintainers, and now it’s protocols and all the companies building on them.

I care about this because governing and interoperability are how we scale and create real systems. You can build a great demo with one agent and a couple of tools. Once you’re connecting to other people’s tools and swapping models in and out, everyone has to agree on how the pieces fit, and you need to know what happens when that changes.

The MCP spec is a good example. It now gives at least twelve months’ notice before a feature gets removed. That sounds like paperwork, but if you’re building something for a client on top of MCP, you really want to know that.

OpenTelemetry is another good one. In 2019 there were two projects doing a lot of the same work, OpenTracing and OpenCensus, and they merged so everybody could build on one standard. This May it [graduated at CNCF](https://www.cncf.io/announcements/2026/05/21/cloud-native-computing-foundation-announces-opentelemetrys-graduation-solidifying-status-as-the-de-facto-observability-standard/). Now the same kind of thing is happening for AI. Arize [donated its OpenInference instrumentation](https://github.com/open-telemetry/community/issues/3467) to OpenTelemetry this summer, and the tools we use to trace agents are converging on shared conventions. (Those conventions are still in development, so there’s work to do.)

MCP went a similar way when Anthropic donated it to AAIF. Somebody builds something useful, a lot of people start depending on it, and it moves to a neutral home where no one company gets to decide everything. That’s the part of governance I find exciting.

It’s still early. One of my favorite conversations this year was about “what is an agent?” and I think that’s still a fair question.

## I’m still building

I’m still building for clients through [Wildflower Software](https://wildflowersoftware.com). I think it makes me better at the governance side, because I have to ship things with the same specs we’re all talking about. A few from this year:

- [Flower shop agents](https://github.com/wildflower-software/flower-shop-agents). Four small agents for orders, inventory, marketing and books, with a person approving things before they happen. I also wrote about why [human-in-the-loop isn’t enough](https://dawnwages.info/bajoran-engineer/2026/10/17/human-in-the-loop-isnt-enough/), because the florist knows a lot that an approve button doesn’t capture.
- [LCARS Online](https://dawnwages.info/bajoran-engineer/2026/10/18/lcars-online/). I gave my data science agents a Star Trek bridge crew and brought them to All Things Open (obviously).
- [A trading intelligence system on Snowflake](https://dawnwages.info/bajoran-engineer/2026/10/22/build-your-own-vs-managed-agents/). 22 dbt models, four agents, and some opinions about managed platforms. The short version is rent the data plane, keep the control plane.

The question I kept running into was who approves what.

I also [moved my agents from Metaflow to Prefect](https://dawnwages.info/bajoran-engineer/2026/10/07/metaflow-to-prefect/) this year, and now I’m hosting the [FastMCP podcast](https://open.spotify.com/show/7EA8jeQWnJV1X5bRZmvoUX)! FastMCP is Prefect’s open source framework for building MCP servers. By [the project’s own count](https://github.com/PrefectHQ/fastmcp) it gets a million downloads a day and some version of it powers 70% of MCP servers, so there are a lot of people to talk to.

*(I do paid work with both AAIF and Prefect. These opinions are mine.)*

## So many conferences

PyTexas, PyCon DE, PyCon US, PyCon Italia, EuroPython, DevRelCon, DjangoCon US, All Things Open, AGNTCon and PyCon Sweden. I got to keynote a few of them, and the breakfast at PyCon Italia was excellent (see photo).

## People I’m celebrating

I always say accountability is an opportunity for celebration, so I want to celebrate some people.

- **Raffaella Suardini** won the [2026 Malcolm Tredinnick Memorial Prize](https://www.djangoproject.com/weblog/2026/nov/19/malcolm-prize-awarded-to-raffaella-suardini/), and she deserves it. It goes to someone who welcomes and supports newcomers in Django, and she’s been doing that with Djangonaut Space, PyCon Italia and Django Girls+.
- **Velda Kiara** is [Vice President of DEFNA](https://www.defna.org/about/), the nonprofit that runs DjangoCon US. She maintains Django Debug Toolbar too. I love seeing her there.
- **Laís Carvalho, Ee Durbin, Elaine Wong and Georgi Ker** got [elected to the PSF Board](https://pyfound.blogspot.com/2026/09/announcing-2026-psf-board-election.html)! I used to chair it and I’m really happy they’re on it. Georgi is a longtime friend and is coming back for another term. Laís and I also gave a talk together at DevRelCon in New York this year.
- **Timnit Gebru** wrote a book! [*Deep Unlearning*](https://bookshop.org/p/books/deep-unlearning-the-rise-of-ai-and-the-radicalization-of-a-tech-idealist-timnit-gebru/17e739b38f4d47d2) comes out February 16, 2027 and I’m excited to read it.

## What’s next

I’m setting up a tower at home so I can run small models and specialized agents on my own hardware. And I’m going to keep doing both sides of this, the governance and the building.

If you’re building agents right now, how does your team decide who approves what they do? I’d love to hear about it.

cccc dddd
