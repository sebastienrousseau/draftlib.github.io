# SPDX-License-Identifier: Apache-2.0 OR MIT
# Site version is recorded in VERSION.
.PHONY: all build audit test contrast validate compress prune clean help

all: build

help:
	@echo "Available Makefile targets:"
	@echo "  make build      - Compile static site using Rust static-site-generator"
	@echo "  make audit      - Run WCAG 2.2 AAA and regression tests"
	@echo "  make contrast   - Verify color tokens against WCAG 2.2 AAA math ratios"
	@echo "  make validate   - Validate Markdown frontmatter schema integrity"
	@echo "  make clean      - Remove build artifacts and temporary files"

build:
	@command -v ssg >/dev/null 2>&1 || { echo "ssg required: mise install (ssg is pinned in mise.toml)"; exit 1; }
	rm -rf public
	ssg build --content _posts --template _layouts --output public
	python3 scripts/minify-css.py public/site.css _layouts/styles.css _layouts/brand.css
	@for a in main.js theme-init.js logo.svg favicon.ico apple-touch-icon.png; do cp -f _layouts/$$a public/$$a 2>/dev/null || true; done
	@h=$$(ls public/highlight.*.css 2>/dev/null | head -1); test -n "$$h" && cp -f "$$h" public/highlight.css || true
	@test -d samples && cp -r samples public/samples || true
	@test -d og && cp -r og public/og || true
	python3 scripts/post-build.py
	python3 scripts/check-content.py docs

audit: contrast validate
	@/usr/bin/python3 scripts/regression-test.py

contrast:
	@/usr/bin/python3 scripts/audit-contrast.py

validate:
	@/usr/bin/python3 scripts/validate-frontmatter.py

clean:
	@rm -rf public docs dist .cache coverage *.log
	@echo "Workspace cleaned."

.PHONY: post-cover test draft-version
draft-version:
	python3 scripts/check-draft-version.py

post-cover:
	rm -rf .cache/post-unit-coverage
	python3 -m trace --count --missing --coverdir .cache/post-unit-coverage --module unittest discover -s scripts -p "test_*.py"
	python3 -c 'from pathlib import Path; import re, sys; profiles = [Path(".cache/post-unit-coverage") / name for name in ["post-build.cover", "regression-test.cover", "check-draft-version.cover"]]; lines = [line for profile in profiles for line in profile.read_text().splitlines()]; missing = [line for line in lines if line.startswith(">>>>>>")]; hits = sum(bool(re.match(r"^ *[1-9][0-9]*:", line)) for line in lines); print(f"post-build coverage: {hits} executed lines, {len(missing)} unexecuted lines"); print("\n".join(missing)); sys.exit(bool(missing) or hits == 0)'

test: build audit post-cover draft-version
	npm audit
	npm run check:html
