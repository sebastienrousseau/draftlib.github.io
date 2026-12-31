---
name: "draft"
short_name: "draft"
title: "Roadmap — draft"
description: "What draft does not yet do, and the sequence for closing those gaps: table and figure extraction, LaTeX and math, OCR for scanned PDFs, and more input formats."
author: "Sebastien Rousseau"
date: "2026-09-01"
language: "en-GB"
layout: "page"
og_card: "roadmap"
breadcrumb: true
permalink: "https://draftlib.com/roadmap/"
logo: "https://cloudcdn.pro/cmn/v1/logos/cmn.svg"
banner: "research-paper"
banner_alt: "A printed research paper on a desk"
eyebrow: "Roadmap"
headline: "Roadmap"
lead: "What draft does not yet do, stated plainly, and the order we mean to close the gaps."
---

draft is deliberate about its limits. A tool that sells verifiability should be
the first to say what it cannot yet verify. This page is the honest list, and
the [FAQ](/faqs/) links here from every limitation it mentions.

## What it does not do yet

### Figures

No reader lets a claim quote a figure, and draft neither draws charts nor copies
a paper's figures. A vision model's description of a picture is the model's own
words and not the page's, so it is dropped. Charts drawn from checked numbers,
and figures kept where their licence allows it, are planned and wait on a
decision.

### LaTeX output and journal styles

An article comes as Markdown, PDF, HTML or DOCX. LaTeX in a venue's own style is
planned and waits on the same decision.

### A literature search by topic

draft reads the works a paper cites, and works that cite it (`--discover`). It
does not search for a subject, so a relevant paper that neither side cites is not
found.

### Papers in other languages

The verification gate is largely language-agnostic: UTF-8, normalisation and
verbatim matching do not assume English. The house-style rules and the repair of
sentence boundaries do.

### A quality score from outside

`draft check` has a published measurement. The articles have none that a person
outside the project scored.

## Done since this page was first written

Table cells become claims with `--reader docling`. LaTeX source is read directly,
and so are HTML and EPUB. Scans are read with `--reader docling` or
`--reader olmocr`. Articles are written as PDF, HTML and DOCX.

## Not planned as the default

A direct API-key mode (`--engine api:anthropic` or `api:openai`) exists for a
machine with no agent CLI. Keyless operation is the whole point, so it is never
chosen for you.

Want something moved up the list? Open an issue on
[GitHub](https://github.com/sebastienrousseau/draft/issues).
