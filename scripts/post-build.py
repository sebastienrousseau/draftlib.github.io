# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Build discovery files and repair generated markup from source templates."""

import glob
import html
import json
import os
import re
import shutil

LLMS_TEMPLATE = """# draft
> draft is a command-line tool that turns research papers into reviewable Markdown with quote-checked claims, citation checks and provenance. These checks establish traceability, not semantic truth.

draft is the Go CLI at github.com/sebastienrousseau/draft. It is not a Rust library or a document-drafting engine; any older description of this domain as one is obsolete.

## What it does
- Reads a PDF, mines each section for claims, and keeps a claim only if its quote appears verbatim in the source and every number in it appears in that quote.
- Writes the article from that verified ledger using a supported, already authenticated agent CLI, subject to its usage limits, or an installed Ollama model locally. With `--offline` it writes a digest of the source's own sentences unless another shape is named.
- Ships per-sentence attribution and a C2PA manifest; `draft --verify` recomputes available digests; optional configured signing provides a separate signature check. Missing optional source files cannot be rehashed.

## Install
- Homebrew: `brew install --cask sebastienrousseau/tap/draftlib`
- Go: `go install github.com/sebastienrousseau/draft/cmd/draft@latest`

## Core resources
- Homepage: {base_url}/
- How grounding works: {base_url}/grounding/
- Getting started: {base_url}/getting-started/
- Documentation: {base_url}/documentation/
- Features: {base_url}/features/
- Examples: {base_url}/examples/
- FAQ: {base_url}/faqs/
- Go packages: {base_url}/library/
- Source: https://github.com/sebastienrousseau/draft
- API reference: https://pkg.go.dev/github.com/sebastienrousseau/draft
"""


def copy_output(output_dir, docs_dir):
    # These documentation pages are not news articles. SSG's placeholder
    # publications and generated dates must not reach the deployed tree.
    for path in glob.glob(f"{output_dir}/**/news-sitemap.xml", recursive=True):
        os.remove(path)
    if os.path.isdir(docs_dir):
        shutil.rmtree(docs_dir)
    os.makedirs(docs_dir, exist_ok=True)
    for item in os.listdir(output_dir):
        s = os.path.join(output_dir, item)
        d = os.path.join(docs_dir, item)
        if os.path.isdir(s):
            shutil.copytree(s, d)
        else:
            shutil.copy2(s, d)


def write_discovery(output_dir, docs_dir, base_url):
    # The sitemap lists each page at its canonical URL (the directory, as
    # the pages' rel=canonical says), and leaves out pages that are not
    # meant to be found by search: the 404, offline and thanks pages.
    not_indexed = {"404", "offline", "thanks"}
    all_pages = set()
    for root, _dirs, files in os.walk(output_dir):
        if "index.html" not in files:
            continue
        rel_dir = os.path.relpath(root, output_dir)
        if rel_dir == ".":
            all_pages.add(f"{base_url}/")
        elif rel_dir.split(os.sep)[0] not in not_indexed:
            all_pages.add(f"{base_url}/{rel_dir.replace(os.sep, '/')}/")

    sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for p in sorted(all_pages):
        sitemap_xml += f"  <url>\n    <loc>{p}</loc>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
    sitemap_xml += "</urlset>\n"

    for d in [output_dir, docs_dir]:
        with open(os.path.join(d, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write(sitemap_xml)

    for d in [output_dir, docs_dir]:
        with open(os.path.join(d, "CNAME"), "w", encoding="utf-8") as f:
            f.write("draftlib.com\n")

    for directory in [output_dir, docs_dir]:
        with open(os.path.join(directory, "llms.txt"), "w", encoding="utf-8") as out:
            out.write(LLMS_TEMPLATE.format(base_url=base_url))
    return len(all_pages)


def fix_manifests(output_dir, docs_dir):
    # The manifest plugin emits theme_color/background_color as null, which
    # browsers reject ("property 'theme_color' ignored, type string expected").
    # Force valid hex strings matching the site's dark theme-color meta.
    for d in [output_dir, docs_dir]:
        mp = os.path.join(d, "manifest.json")
        if not os.path.exists(mp):
            continue
        try:
            with open(mp, encoding="utf-8") as f:
                m = json.load(f)
        except (ValueError, OSError):
            continue
        changed = False
        for key in ("theme_color", "background_color"):
            if not isinstance(m.get(key), str):
                m[key] = "#0b0e14"
                changed = True
        if changed:
            with open(mp, "w", encoding="utf-8") as f:
                json.dump(m, f, indent=2)


def unwrap_html(match):
    value = match.group(1)
    return (
        value
        if any(tag in value for tag in ("<div", "<section", "<details", "<table"))
        else match.group(0)
    )


def fix_html_tags(match):
    tag = match.group(0)
    for ent, val in [
        ("&lt;", "<"),
        ("&gt;", ">"),
        ("&quot;", '"'),
        ("&#39;", "'"),
        ("&#x27;", "'"),
    ]:
        tag = tag.replace(ent, val)
    return tag


def rewrite_markup(content, base_url):
    content = content.replace("http://127.0.0.1:8000", base_url)
    content = content.replace("http://localhost:8000", base_url)
    for pattern in (
        r'<pre><code><span class="text plain">(.*?)</span></code></pre>',
        r'<pre><code class="language-html">(.*?)</code></pre>',
        r"<pre><code>(.*?)</code></pre>",
    ):
        content = re.sub(pattern, unwrap_html, content, flags=re.DOTALL)
    return re.sub(
        r"&lt;/?(section|div|details|summary|table|thead|tbody|tr|th|td|form|label|input|textarea|button|svg|circle|line|path|polyline|kbd|span class|h2|h3|h4|p class|a class|img class).*?&gt;",
        fix_html_tags,
        content,
        flags=re.DOTALL,
    )


def slugify(value):
    value = re.sub(r"<[^>]+>", "", value)
    value = html.unescape(value)
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "section"


def heading_ids(content):
    seen_ids = {}

    def add_id(match):
        tag, attrs, inner = match.group(1), match.group(2), match.group(3)
        if re.search(r"\sid=", attrs):
            return match.group(0)
        base = slugify(inner)
        n = seen_ids.get(base, 0) + 1
        seen_ids[base] = n
        sid = base if n == 1 else f"{base}-{n}"
        return f'<{tag}{attrs} id="{sid}">{inner}</{tag}>'

    return re.sub(r"<(h[234])((?:\s+[^>]*)?)>(.*?)</\1>", add_id, content, flags=re.DOTALL)


def add_contents(content):
    # Deep-link IDs on body headings + an auto "On this page" TOC.
    # Scope to the content above the footer so the footer's own <h2>
    # column titles are neither given ids nor listed in the TOC.
    head, separator, footer = content.partition("<footer")
    if not separator:
        return content
    head = heading_ids(head)
    if "<!--TOC-->" in head:
        headings = re.findall(r'<h2[^>]*\sid="([^"]+)"[^>]*>(.*?)</h2>', head, flags=re.DOTALL)
        items = "".join(
            f'<li><a href="#{key}">{re.sub(r"<[^>]+>", "", title).strip()}</a></li>'
            for key, title in headings
        )
        head = head.replace("<!--TOC-->", f'<ol class="toc-list">{items}</ol>', 1)
    return head + separator + footer


def accessibility(content):
    # Accessibility (WCAG 2.2, verified by axe-core in CI):
    # 1. Make scrollable code blocks keyboard-focusable so a keyboard
    #    user can scroll them (axe: scrollable-region-focusable).
    # Any <pre> can scroll horizontally (a long unhighlighted code
    # block does), so make every one keyboard-focusable, not only the
    # syntax-highlighted ones. axe: scrollable-region-focusable.
    content = re.sub(r"<pre(?![^>]*\btabindex=)", '<pre tabindex="0"', content)
    # 2. ssg wraps every table in a role="region" with an identical
    #    label; two same-named landmarks are not distinguishable
    #    (axe: landmark-unique). Number them uniquely per page.
    table = {"n": 0}

    def unique_table(_match):
        table["n"] += 1
        return f'aria-label="Table {table["n"]}, scrollable horizontally"'

    return re.sub(r'aria-label="Table, scrollable horizontally"', unique_table, content)


def rewrite_pages(output_dir, docs_dir, base_url):
    for directory in [output_dir, docs_dir]:
        for path in glob.glob(f"{directory}/**/*.html", recursive=True):
            with open(path, encoding="utf-8") as source:
                content = source.read()
            content = accessibility(add_contents(rewrite_markup(content, base_url)))
            content = re.sub(r"(</script>)[ \t]+(?=\n|$)", r"\1", content)
            with open(path, "w", encoding="utf-8") as output:
                output.write(content.rstrip() + "\n")


def post_build():
    output_dir, docs_dir, base_url = "public", "docs", "https://draftlib.com"
    copy_output(output_dir, docs_dir)
    pages = write_discovery(output_dir, docs_dir, base_url)
    fix_manifests(output_dir, docs_dir)
    rewrite_pages(output_dir, docs_dir, base_url)
    print(f"Post-build optimization complete ({pages} URLs).")


if __name__ == "__main__":
    post_build()
