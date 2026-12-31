#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Verify that draftlib.com pages reflect the current draft release series.

Compares the newest draft SemVer named in _posts/*.md against the latest
published sebastienrousseau/draft release and fails when the site lags by more
than one patch release, or when any legacy 0.0.3x output remains.
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

RELEASES = "https://api.github.com/repos/sebastienrousseau/draft/releases/latest"
VERSION_RE = re.compile(r"(?:draft\s+v?|since\s+v?|\"version\":\s*\"v?)(\d+)\.(\d+)\.(\d+)\b(?!\.\d)", re.IGNORECASE)
LEGACY_RE = re.compile(r"\b0\.0\.3\d\b(?!\.\d)")
OFFLINE_FLOOR = (0, 0, 62)


def parse_semver(text: str) -> tuple[int, int, int]:
    parts = text.removeprefix("v").strip().split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError(f"invalid semver: {text!r}")
    return int(parts[0]), int(parts[1]), int(parts[2])


def fmt_semver(ver: tuple[int, int, int]) -> str:
    return f"{ver[0]}.{ver[1]}.{ver[2]}"


def scan_site_versions(posts_dir: Path) -> tuple[list[tuple[int, int, int]], list[str]]:
    versions: list[tuple[int, int, int]] = []
    legacy_hits: list[str] = []
    for md in sorted(posts_dir.glob("*.md")):
        content = md.read_text(encoding="utf-8")
        for hit in LEGACY_RE.findall(content):
            legacy_hits.append(f"{md.name}:{hit}")
        for major, minor, patch in VERSION_RE.findall(content):
            versions.append((int(major), int(minor), int(patch)))
    return versions, legacy_hits


def fetch_latest_release() -> tuple[int, int, int]:
    req = urllib.request.Request(RELEASES)
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        tag = json.load(resp)["tag_name"]
    return parse_semver(tag)


def is_within_tolerance(site_ver: tuple[int, int, int], latest_ver: tuple[int, int, int]) -> bool:
    if site_ver[:2] > latest_ver[:2]:
        return True
    if site_ver[:2] < latest_ver[:2]:
        return False
    return site_ver[2] >= latest_ver[2] - 1


def check_site(posts_dir: Path, latest_ver: tuple[int, int, int]) -> list[str]:
    versions, legacy_hits = scan_site_versions(posts_dir)
    errors: list[str] = []
    if legacy_hits:
        errors.append("legacy 0.0.3x version(s) found: " + ", ".join(legacy_hits))
    if not versions:
        errors.append(f"no concrete draft version named under {posts_dir}")
        return errors
    newest = max(versions)
    if not is_within_tolerance(newest, latest_ver):
        errors.append(
            f"site pages name draft {fmt_semver(newest)}; latest release is "
            f"{fmt_semver(latest_ver)} (older than previous patch release)"
        )
    return errors


def resolve_target_version(argv: list[str]) -> tuple[int, int, int]:
    if "--latest" in argv:
        idx = argv.index("--latest")
        if idx + 1 >= len(argv):
            raise ValueError("--latest requires a X.Y.Z argument")
        return parse_semver(argv[idx + 1])
    if "--offline" in argv:
        return OFFLINE_FLOOR
    return fetch_latest_release()


def main(argv: list[str] | None = None, root: Path | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    base = root if root is not None else Path(__file__).resolve().parents[1]
    target = resolve_target_version(args)
    errors = check_site(base / "_posts", target)
    for err in errors:
        print(f"::error::{err}")
    if not errors:
        newest = max(scan_site_versions(base / "_posts")[0])
        print(f"draft {fmt_semver(newest)} on site matches target {fmt_semver(target)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
