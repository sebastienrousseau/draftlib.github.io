#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Check generated assets and security markup independently of HTML layout."""

import os
import sys
from html.parser import HTMLParser


class SecurityMeta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.has_csp = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "meta" and values.get("http-equiv", "").lower() == "content-security-policy":
            self.has_csp = self.has_csp or bool(values.get("content", "").strip())


def essential_errors(docs):
    required = [
        "robots.txt",
        "sitemap.xml",
        "manifest.json",
        "rss.xml",
        "search-index.json",
        "CNAME",
        "llms.txt",
    ]
    return [
        f"Missing or empty essential file: {name}"
        for name in required
        if not os.path.isfile(os.path.join(docs, name))
        or os.path.getsize(os.path.join(docs, name)) == 0
    ]


def client_errors(docs):
    files = [
        name
        for name in os.listdir(docs)
        if (name.startswith("main.") and name.endswith(".js")) or name == "main.js"
    ]
    if not files:
        return ["Missing client engine script (main.js)"]
    contents = []
    for name in files:
        with open(os.path.join(docs, name), errors="ignore") as source:
            contents.append(source.read())
    text = "\n".join(contents)
    return [
        f"client scripts are missing {label}"
        for marker, label in [
            ("themeToggle", "Theme Switcher"),
            ("ssg-search-btn", "Search Engine"),
            ("navToggle", "Mobile Nav toggle"),
        ]
        if marker not in text
    ]


def html_errors(docs):
    errors = []
    for path in glob_html(docs):
        relative = os.path.relpath(path, docs)
        with open(path, errors="ignore") as source:
            content = source.read()
        parser = SecurityMeta()
        parser.feed(content)
        if not parser.has_csp:
            errors.append(f"{relative} missing CSP meta tag")
        if 'class="skip-link"' not in content:
            errors.append(f"{relative} missing skip-link")
    return errors


def run_regression():
    repo_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    docs = os.path.join(repo_path, "docs")
    print(f"Running Automated Regression Test on: {repo_path}")
    errors = essential_errors(docs) + client_errors(docs) + html_errors(docs)
    if errors:
        print(f"\n[❌ ERRORS ({len(errors)})]:")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)
    print("\n[✅ PASSED]: 100% regression tests passed with zero errors!\n")


def glob_html(directory):
    return [
        os.path.join(root, name)
        for root, _, files in os.walk(directory)
        for name in files
        if name.endswith(".html")
    ]


if __name__ == "__main__":
    run_regression()
