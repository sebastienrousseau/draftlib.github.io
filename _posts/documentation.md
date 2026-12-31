---
name: "draft"
short_name: "draft"
title: "Documentation — draft"
description: "Install draft, run your first paper-to-post in a minute, understand the four-phase run, and read the full command-line reference — with real terminal output at every step."
author: "Sebastien Rousseau"
date: "2026-09-01"
language: "en-GB"
layout: "page"
toc: true
og_card: "documentation"
breadcrumb: true
permalink: "https://draftlib.com/documentation/"
logo: "https://cloudcdn.pro/cmn/v1/logos/cmn.svg"
banner: "research-paper"
banner_alt: "A printed research paper on a desk"
eyebrow: "Docs"
headline: "Documentation"
lead: "Install draft, run your first paper in a minute, and read the full command-line reference — with real terminal output at every step."
---

Terminal panels and the abbreviated JSON below are illustrative. Check the
[release documentation](https://github.com/sebastienrousseau/draft#usage) and
`draft --help` for the full current command contract.

draft is a command-line tool that turns a research PDF into a reviewable
Markdown article with a verified claim ledger and per-sentence attribution.
Unattributed sentences and semantic correctness still require review. This page takes you from a clean machine to a checked, published
article, then documents every flag, output and failure mode.

New to the idea? Read [how grounding works](/grounding/) first — it explains the
gate that makes the output trustworthy. Ready to run it? Start below.

## Overview

After source resolution, a run moves a paper through these phases. Only two of them call a model; the rest
are deterministic Go.

1. **Read and section.** The PDF is read to text and split into sections.
2. **Extract and verify.** Each section is mined for claims, and a claim
   survives only if its quote appears verbatim in the source and every number
   in it appears in that quote.
3. **Write.** The verified ledger — and nothing else — is arranged into an
   article in your house style.
4. **Validate and save.** Attribution records which sentences match verified
   claims. A C2PA manifest records digests; signing requires configured credentials.

<div class="callout callout-note">
<span class="callout-label">Before you start</span>
The default session path needs no API key. Online, it drives an AI coding-agent CLI you
are already logged into; offline, it uses a local model. Your PDF is read on
your machine. See <a href="/compliance/">provenance &amp; compliance</a> for
exactly what leaves it.
</div>

## Install

Pick one. Homebrew is the shortest path on macOS; `go install` works anywhere
with a Go toolchain.

**Homebrew (macOS)**

```sh
brew install --cask sebastienrousseau/tap/draftlib
```

**Go toolchain (any platform)**

```sh
go install github.com/sebastienrousseau/draft/cmd/draft@latest
```

**From source**

```sh
git clone https://github.com/sebastienrousseau/draft
cd draft && make build
```

### Dependencies by platform

draft reads PDFs with `pdftotext` (Poppler) and, offline, writes with a local
[Ollama](https://ollama.com) model. `.docx` is read by `textutil` on macOS
(built in) or by `--reader docling` anywhere.

| Platform | Poppler (`pdftotext`) | Ollama (offline writing) |
| --- | --- | --- |
| **macOS** | `brew install poppler` | `brew install ollama` |
| **Debian / Ubuntu** | `sudo apt-get install poppler-utils` | `curl -fsSL https://ollama.com/install.sh \| sh` |
| **Fedora** | `sudo dnf install poppler-utils` | `curl -fsSL https://ollama.com/install.sh \| sh` |
| **Windows** | `scoop install poppler` (or `choco install poppler`) | download from [ollama.com/download](https://ollama.com/download) |

You need Poppler only for PDF input, and Ollama only for offline runs.

## Quickstart

From a clean machine to a checked article in four steps.

### 1. Check the machine

`draft --doctor` reports what draft can find: readers, backends, and the paths
it will read from and write to. You need one online backend **or** a running
Ollama server.

<div class="figure">
<div class="terminal">
  <div class="terminal-bar" aria-hidden="true"><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-title">draft --doctor</span></div>
  <div class="terminal-screen" tabindex="0" role="group" aria-label="draft --doctor output">
<p class="tui-head">SOURCE TOOLING</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>pdftotext            /opt/homebrew/bin/pdftotext</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>docling              --reader docling: tables and structure, slower</p>
<p class="tui-head">BACKENDS</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>claude               session provider</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>copilot              session provider</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>ollama               responding at http://127.0.0.1:11434</p>
<p class="tui-head">PATHS</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>drafts (--out)       ~/Drop/Drafts</p>
<p class="tui-out">Ready. Run draft --dry-run &lt;source&gt; to check a specific paper.</p>
  </div>
</div>
<p class="term-caption">Real <code>draft --doctor</code> output. A green tick is a backend draft can use; run <code>--dry-run</code> to check one specific paper without calling a model.</p>
</div>

### 2. Run a paper

Point draft at a PDF. In `auto` mode it picks the first backend you are logged
into and shows a live view of the four phases as they run.

```sh
draft "2603.23420.pdf"
```

<div class="figure">
<div class="terminal">
  <div class="terminal-bar" aria-hidden="true"><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-title">draft — live run</span></div>
  <div class="terminal-screen" tabindex="0" role="group" aria-label="the draft terminal UI during a run">
<p class="tui-headline"><span class="tui-wordmark">draft</span>  ⧇ Drafting Grounded Articles — claude · sonnet · 900–1200 words</p>
<hr class="tui-rule">
<div class="tui-cols">
<div class="tui-col">
<p class="tui-section">Queue</p>
<p class="tui-phase tui-run"><span class="tui-count">[1/1]</span> <span class="tui-marker">⠙</span>2603.23420.pdf</p>
<p class="tui-section">Pipeline</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Resolve source</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Read and section</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Extract claims</p>
<p class="tui-phase tui-run"><span class="tui-marker">⠙</span>Write article</p>
<p class="tui-phase tui-pending"><span class="tui-marker">·</span>Validate and save</p>
<p class="tui-section">Log</p>
<p class="tui-log">· read 5 section(s)</p>
<p class="tui-log">· 6 claim(s) verified, 9 dropped</p>
<p class="tui-log">· writing…</p>
</div>
<div class="tui-col">
<p class="tui-section">Live Draft</p>
<p class="tui-status"><span class="tui-marker tui-spin">⠙</span> writing, 342 words visible</p>
<p><span aria-hidden="true"><span class="tui-progressbar">████████████████</span><span class="tui-progressempty">░░░░░░░░░░░░</span></span> <span class="tui-pct">57%</span></p>
<p class="tui-preview">## Router-S: conditional compute at a fixed budget<br><br>Router-S reaches a validation loss of 3.41 against a dense baseline on an identical token budget — but the same evaluation reports that seed variance exceeds the gap being measured, which is the more important number to sit with.<br><br>Sparse routing is designed to cut the compute spent on tokens that are trivially predictable<span class="tui-pcursor">▋</span></p>
</div>
</div>
<p class="tui-shortcuts">[q] quit · [j/k] up/down · [pgup/pgdn] page</p>
  </div>
</div>
<p class="term-caption">The draft terminal UI mid-run. On the left, the queue and the five-phase pipeline with a live log; on the right, the <strong>Live Draft</strong> panel — a status line, a progress bar, and the grounded article previewing as it is written, sentence by sentence. Prefer no UI? Add <code>--print</code> (paths to stdout) or <code>--json</code> (one JSON object per job).</p>
</div>

When it finishes, the summary line reports the result:

<div class="figure">
<div class="terminal">
  <div class="terminal-bar" aria-hidden="true"><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-title">draft — complete</span></div>
  <div class="terminal-screen" tabindex="0" role="group" aria-label="a completed run">
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Resolve source</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Read and section</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Extract claims <span class="tui-note">· 6 verified, 9 dropped</span></p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Write article</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>Validate and save</p>
<p class="tui-out">✓ 1,066 words via claude in 3m 54s · 16,230 tokens · $0.52</p>
  </div>
</div>
<p class="term-caption">A finished run. Nine of fifteen candidate claims were dropped by the gate — that is grounded-by-construction working, not a bug. A thin source yields a short draft rather than a padded one.</p>
</div>

### 3. Inspect the article set

Each run writes one article as a dated set: three files that stay in sync, a PDF
to read or print, and three that a reader can check.

```text
~/Drop/Drafts/2026-07-29/
├── source/2026-07-29-<slug>-body.md          # the article — edit this
├── yaml/2026-07-29-<slug>-frontmatter.yaml   # adjacent frontmatter
├── final/2026-07-29-<slug>-final.md          # combined, ready to publish
├── final/2026-07-29-<slug>-final.pdf         # the same article, to read or print
└── provenance/
    ├── 2026-07-29-<slug>-attribution.json    # which claim backs each sentence
    ├── 2026-07-29-<slug>-c2pa.json           # C2PA manifest
    └── 2026-07-29-<slug>-run.jsonl           # the run: phases, engines, timings
```

Edit the body, then regenerate the frontmatter and the combined Markdown in place
with `draft --frontmatter <body.md>`. Your curated fields are preserved; only
missing ones are rebuilt. The command names a PDF that the edit left behind. See [the article set](#the-article-set) for the rules.

### 4. Verify it

`draft --verify` recomputes the digests and confirms the article still matches
the ledger it was written from.

<div class="figure">
<div class="terminal">
  <div class="terminal-bar" aria-hidden="true"><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-dot"></span><span class="terminal-title">draft --verify …-final.md</span></div>
  <div class="terminal-screen" tabindex="0" role="group" aria-label="draft --verify output">
<p class="tui-head">PROVENANCE</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>made by            draft [installed version]</p>
<p class="tui-phase tui-pending"><span class="tui-marker">·</span>written with       claude sonnet</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>article            unchanged since it was written (64261b97…)</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>claim ledger       matches the verified claims</p>
<p class="tui-head">GROUNDING</p>
<p class="tui-phase tui-pending"><span class="tui-marker">·</span>claims             6 verified</p>
<p class="tui-phase tui-pending"><span class="tui-marker">·</span>attribution        13 of 36 sentences rest on a claim</p>
<p class="tui-head">SOURCES</p>
<p class="tui-phase tui-done"><span class="tui-marker">✓</span>two-column.pdf     unchanged since it was read</p>
<p class="tui-out">Verified. The article matches the provenance written beside it.</p>
  </div>
</div>
<p class="term-caption">Edit a sentence the ledger did not support and re-run this: verification fails. Download a real, verifiable set on the <a href="/compliance/">provenance &amp; compliance</a> page and run <code>--verify</code> on it yourself.</p>
</div>

## The run, phase by phase

The live view above maps one-to-one onto the pipeline. Each phase reports as it
completes:

| Phase | What happens | Model call? |
| --- | --- | --- |
| **Resolve source** | Locate the file; bare names resolve against `~/Drop/Drafts/Sources`. | No |
| **Read and section** | `pdftotext` (or `--reader docling`) extracts text; it is split into sections. | No |
| **Extract claims** | One call per section mines claims; each is checked against the source and dropped unless its quote is verbatim. | Yes |
| **Write article** | One call arranges the verified ledger into an article in your house style. | Yes |
| **Validate and save** | House-style checks run; the set is written with attribution and a C2PA manifest. | No |

<div class="callout callout-tip">
<span class="callout-label">Tip</span>
The deterministic path — read, section, gate, validate — runs in about a tenth
of a second on a 62-page paper. Everything else is model latency, which depends
on your engine, not on draft. See the <a href="/benchmarks/">benchmarks</a>.
</div>

## Choosing an engine

In `auto` mode draft walks a preference list and uses the first backend you are
logged into. Force one with `--engine <name>`, or split the two model phases
with `--extract-engine` and `--write-engine`.

**Verified, used by auto mode:** `claude`, `copilot`, `codex`, `agy`. They run
without tools. `claude-acp` is verified too, but keeps its own tools, and a turn
that runs one fails.

**Experimental** (output unverified, or tools not taken away; auto uses them only
with `--experimental`): `cursor-agent`, `amp`, `crush`, `goose`, `grok`, `qwen`,
`gemini-acp`, `codex-acp`.

**Offline:** `--engine ollama` runs the whole pipeline against a local model. If
an online call fails because you are offline, draft fails over to Ollama and
stays there for the rest of the run.

`--offline` goes further: it allows no network at all, only Ollama on this
machine, and since 0.0.61 it writes a [quoting digest](#the-quoting-digest)
instead of an article. The default local model is `qwen3.5:4b`; fetch it with
`ollama pull qwen3.5:4b` while you still have a connection.

### The quoting digest

A digest prints what the source says in the source's own sentences, in quotation
marks, each with its page. Around four to six quotations it adds a headline, key
points and a table of restated figures.

`--offline` writes one because a small local model also writes sentences that
link the facts, and no check tells a false one from a true one. In three rounds
of four papers, every article `qwen3.5:4b` wrote held at least one false or
overstated sentence. The digest leaves those linking sentences out.

| You run | You get |
| --- | --- |
| `draft --offline paper.pdf` | A quoting digest |
| `draft --offline --skeleton article paper.pdf` | An article, marked as needing review |
| `draft --engine ollama paper.pdf` | An article, marked as needing review |
| `draft --skeleton digest paper.pdf` | A quoting digest, from any engine |

The key points, headings and table are the model's shorter wording of single
sentences. draft leaves out a line that drifts from its sentence in a way it can
detect, but a wrong one can still pass, so read them against the source.

What a local model writes is saved with `draft_review: "needs review"` in its
frontmatter. Recording a review with `--attest` turns that into `"reviewed"`.

<div class="callout callout-note">
<span class="callout-label">No API key</span>
A session backend uses that tool's own logged-in session — the same credentials
you already use with the CLI directly. draft stores no keys and adds no network
calls of its own.
</div>

**Escape hatch (opt-in):** on a machine with no agent CLI, `--engine
api:anthropic` or `--engine api:openai` calls a hosted API directly, reading
your own key from `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`. It is never chosen by
`auto` mode — the keyless agent-session path stays the default — and it fails
over to Ollama like any other backend.

## Readers

| Reader | Use it for | Speed |
| --- | --- | --- |
| `pdftotext` (default) | Most PDFs. A 62-page paper in about 110&nbsp;ms. | Fast |
| `--reader docling` | Papers where tables and structure matter; reads PDF and DOCX on every platform. Mines table cells into claims. | Slower |
| `--reader olmocr` | Vision OCR for scanned pages, tables and maths; requires an installed compatible model/server. | Model and hardware dependent |
| `--reader auto` | Uses native PDF text and sends difficult pages to the configured OCR reader. | Depends on pages routed to OCR |

PDF, Markdown, plain text, HTML, EPUB, DOCX and **LaTeX (`.tex`)** are accepted.
LaTeX is read directly with no external tool, keeping a formula as exact text
where `pdftotext` would scramble it. A `.csv`, `.tsv` or `.json` results file
grounds the numbers in an article. draft also downloads a source named by its
arXiv number, its DOI when an open-access copy is known, or an `https` address:

```sh
draft 2604.05018
draft --merge paper.pdf results.csv
```

## Command reference

```text
draft [flags] <source> [more-sources...]
```

Bare filenames resolve against `~/Drop/Drafts/Sources`. Each source becomes its
own draft, processed as a queue.

### Engine and model

| Flag | Description |
| --- | --- |
| `--engine <mode>` | `auto` (default), `ollama`, a provider name, or `api:<provider>` |
| `--extract-engine <m>` | Backend for claim extraction (default: `--engine`) |
| `--write-engine <m>` | Backend for writing (default: `--engine`) |
| `--model <name>` | Session-provider model override (e.g. `opus`) |
| `--experimental` | Let auto mode use experimental providers |
| `--offline` | No network: only Ollama on this machine. Writes a quoting digest unless `--skeleton` names another shape |
| `--num-ctx <n>` | Least Ollama context (default `8192`); a call that needs more gets it |
| `--num-predict <n>` | Ollama max output tokens (default `6000`) |

### Reading and grounding

| Flag | Description |
| --- | --- |
| `--reader <name>` | `pdftotext` (default), `docling`, `olmocr` or `auto` |
| `--style <file>` | JSON house-style file: word band, banned vocabulary, language variant |
| `--strict-numbers` | Fail on a number found in no verified claim |
| `--second-gate` | Opt-in semantic pass: drop verified claims a local model finds unsupported by their quote |
| `--resolve-refs` | Check cited references with arXiv, Crossref and OpenAlex, so the article can cite them |
| `--check-citations` | Check that each cited work says what the citing claim says |
| `--discover <n>` | Also read up to `n` works the source cites, or that cite it |
| `--no-cache` | Re-extract instead of reusing cached claims |
| `--clear-cache` | Delete every cached claim extraction and exit |

### Output and workflow

| Flag | Description |
| --- | --- |
| `--out <dir>` | Directory to write drafts into (default `~/Drop/Drafts`) |
| `--sources-dir <dir>` | Directory bare filenames resolve against |
| `--skeleton <name>` | Shape of the output: `article` (default; `digest` with `--offline`), `landscape`, `related-work`, `brief`, `explainer`, `digest`, or a `.json` file |
| `--format <list>` | Files beside the Markdown: `pdf` (default), `html`, `docx`, or `none` |
| `--merge` | Combine all sources into one draft |
| `--resume` | Carry on from an earlier attempt: its verified ledger and finished writing steps |
| `--review <draft.md>` | Enhance an existing draft with surgical edits |
| `--frontmatter <file>` | Regenerate frontmatter and the final article |
| `--verify <file>` | Check an article against its provenance, and exit |
| `--keep-artifacts` | Keep prompt/ledger files beside a successful draft |

### Modes and info

| Flag | Description |
| --- | --- |
| `--print` | Run without the UI; print draft paths to stdout |
| `--json` | Machine-readable output: one JSON object per job, or a verification record with `--verify` |
| `--dry-run` | Report what a run would do, without calling a model |
| `--doctor` | Check that this machine can run draft, and exit |
| `--completion <sh>` | Print a completion script: `bash`, `zsh`, or `fish` |
| `--version` | Print version and exit |
| `-h, --help` | Show help |

### Examples

```sh
draft "2603.23420.pdf"                  # one paper
draft a.pdf b.pdf c.pdf                 # three drafts, queued
draft --merge notes.md paper.pdf        # combine into a single draft
draft --engine ollama paper.pdf         # force the local model
draft --review draft.md paper.pdf       # enhance an existing draft
draft --frontmatter source/x-body.md    # regenerate the yaml + final set
draft check paper.pdf                   # check a manuscript's references
```

## Checking a manuscript

`draft check` reads a manuscript that draft did not write (PDF, LaTeX, Markdown
or DOCX) and looks up each entry of its reference list. It reports entries that
exist nowhere, entries whose details belong to another work, citations without
an entry, and retracted works.

```sh
draft check paper.pdf
draft check --bib refs.bib --json paper.tex > report.json
draft check --sarif paper.pdf > report.sarif
```

On 300 wrong references it had not seen, draft 0.0.64 reported 287, and it
reported 7 of 150 right ones. Those were single references: reading a list out of
a PDF can add faults of its own, so look at each finding before acting on it.
[How it was measured](https://github.com/sebastienrousseau/draft/blob/main/docs/draftbench.md#references-not-seen-before).

## The article set

**One article. Three files. Always in sync.** Plus a PDF, and the provenance a
reader can check. Edit the body, then run `draft --frontmatter <body.md>` to regenerate the frontmatter
and combined document. Three rules make that safe to run at any time:

1. **The filename is the article's identity.** Its date and slug drive every URL
   in the frontmatter. Retitle the article and the permalink holds.
2. **Your edits always win.** Curated fields are preserved verbatim; only missing
   ones are generated. Delete a field to have it rebuilt.
3. **Unchanged input is a no-op.** Reprocessing a set that has not changed
   rewrites every file byte for byte identically.

### The PDF

Every new draft has a PDF beside its Markdown. It is A4, tagged for screen
readers, with bookmarks and described links, and veraPDF finds no fault in it
for PDF/UA-2 and PDF/A-4f. A program can check only part of accessibility, and
nobody has read one with a screen reader yet. Where draft knows the source's
address, a QR code at the end opens it. `--format html,docx` writes other
formats, and `--format none` the Markdown alone.

### What is not regenerated

The provenance files are written once, by the run that produced the article, and
are not regenerated: they describe the article the ledger was verified against.

## Provenance and verification

Every set ships a per-sentence attribution file and a C2PA manifest.
`draft --verify <final.md>` recomputes the digests and reports whether the
article, the ledger and the sources are all unchanged. It is the reader's check,
not just yours — anyone with the files can run it.

**Signed credentials (opt-in).** Configure a signing certificate chain and key
(`DRAFT_C2PA_CERT` / `DRAFT_C2PA_KEY`, with `c2patool` installed) and draft also
writes a signed, detached `.c2pa` credential bound to the article; `draft
--verify` then validates its signature and trust chain as well as the digests.
Without a certificate the manifest stays an unsigned definition, exactly as
before.

**A portable record.** `draft --verify --json` prints a self-contained
`draft.verification-record/v1` — the article digest and whether it matches, the
grounding summary, the signature state, and the overall verdict — that a script
or another tool can consume and re-check without the CLI.

See [provenance &amp; compliance](/compliance/) for what the manifest contains,
how it maps to AI-disclosure rules, and a real set you can download and verify.

## House style

`--style <file>` points draft at a JSON house-style file: a word band, a banned
vocabulary, and a language variant. Style is **enforced** on the finished draft,
not merely requested — a draft that breaks a rule is corrected, not shipped.

## Configuration and environment

Most flags have an environment-variable equivalent, useful for CI or a shared
default:

```text
DRAFT_ENGINE, DRAFT_EXTRACT_ENGINE, DRAFT_WRITE_ENGINE, DRAFT_EDIT_ENGINE,
DRAFT_MODEL_SESSION, DRAFT_MODEL, DRAFT_WRITE_MODEL, DRAFT_EXTRACT_MODEL,
DRAFT_EDIT_MODEL, DRAFT_NUM_CTX, DRAFT_NUM_PREDICT, DRAFT_STRICT_NUMBERS,
DRAFT_SECOND_GATE, DRAFT_READER, DRAFT_DRAFTS_DIR, DRAFT_SOURCES_DIR,
DRAFT_CACHE_DIR, DRAFT_NO_CACHE, DRAFT_C2PA_CERT, DRAFT_C2PA_KEY,
DRAFT_C2PA_ALG, OLLAMA_HOST
```

Set `DRAFT_SHOW_LOGO=0` to suppress the nib mark in `--help`. Publisher identity
for the C2PA manifest is configured with the `DRAFT_SITE_*` variables.

### Config files

For defaults you would otherwise repeat, draft reads a project `draft.toml` in
the working directory and a user `~/.config/draft/config.toml` (honouring
`XDG_CONFIG_HOME`). A project file counts only after you trust it with
`draft --trust-config`, since it can come with a folder somebody else made. They set the same settings as the flags — `engine`,
`extract-engine`, `write-engine`, `edit-engine`, `reader`, `model`, the Ollama
models, `out`, `sources-dir`, `style`, and the `c2pa-cert` / `c2pa-key` /
`c2pa-alg` signing keys.

Precedence is **flags &gt; environment &gt; project file &gt; user file &gt;
built-in default**, so adding a config file never changes what an existing
command already does. `DRAFT_CONFIG` names an explicit file; `DRAFT_NO_CONFIG`
disables the layer. The parser is a dependency-free flat `key = value` reader —
no new module.

```toml
# draft.toml
engine = "claude"
reader = "docling"
out    = "~/Drafts"
```

## Troubleshooting

<div class="callout callout-warning">
<span class="callout-label">No text in the PDF</span>
A scanned PDF has no text layer, so the default reader stops and says so. Use
<code>--reader docling</code>, which falls back to its own OCR, or
<code>--reader olmocr</code> on a machine with at least 16&nbsp;GB of memory.
</div>

**No backend found.** Run `draft --doctor`. Log into one supported agent CLI, or
install Ollama and start it for offline runs. You need exactly one.

**A thin ledger.** A source with few checkable claims yields a short draft by
design. draft never pads; a short draft means the paper offered little the gate
could verify.

**Offline model not pulled.** `--engine ollama` needs the model downloaded
beforehand and the Ollama server running. `draft --doctor` reports whether it is
reachable.

**A run failed partway.** The verified ledger is left on disk. Re-run with
`--resume` to skip straight to writing rather than re-paying for extraction.

## Next steps

- [How grounding works](/grounding/) — the nine-check gate, in detail.
- [Examples](/examples/) — a sentence, its source span, and the attribution that binds them.
- [Provenance &amp; compliance](/compliance/) — a real set you can download and verify.
- [Go packages](/library/) — every capability as an importable Go package.
- [Roadmap](/roadmap/) — what draft does not yet do.
