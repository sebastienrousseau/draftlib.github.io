---
name: "draft"
short_name: "draft"
title: "draft — From paper to post. Grounded."
description: "Turn research papers into reviewable Markdown with quote-checked claims, citation checks and provenance."
author: "Sebastien Rousseau"
date: "2026-09-06"
language: "en-GB"
layout: "index"
og_card: "home"
software_app: true
permalink: "https://draftlib.com/"
banner: "research-paper"
banner_alt: "A printed research paper on a desk"
eyebrow: "draft"
headline: "From paper to post. Grounded."
lead: "Research papers in, reviewable Markdown out. Claims checked against source quotes, with citation checks and provenance."
---

## Why draft

Models can invent plausible facts. Draft checks quoted evidence and numbers
before passing claims to the writer. These checks establish traceability, not
semantic entailment or truth.

Online, it writes through whichever AI coding-agent CLI you already have —
Claude, Codex, Copilot, Cursor, Grok and more — using that tool's own logged-in
session, subject to the provider’s usage limits. Installed Ollama models support
local generation. `--offline` enforces the documented network restrictions on
supported hosts, and writes a [quoting digest](/documentation/#the-quoting-digest)
of the paper's own sentences rather than an article.

Before writing, your
sources are mined for claims, and a claim survives only if its quote appears
verbatim in the source and every number in it appears in that quote. That
verified ledger is the only factual substrate the writer is given. Review the article and its recorded limitations before publication.

Point it at one paper or twenty. Each becomes its own draft, and every draft
ships with a per-sentence attribution and a C2PA manifest so a reader can check
it against its sources.
