# Changelog

## [0.0.6] - Unreleased

- Describe draft 0.0.64: a PDF beside every article, `draft check` and what was
  measured of it, sources by arXiv number or DOI, and results files.
- Take from the roadmap what draft does already: table cells, LaTeX and HTML
  sources, scanned PDFs, and output in HTML and DOCX. Name what it does not.
- Correct two false statements: Cursor and Grok are experimental, not used by
  `auto`, and a C2PA manifest is signed only with your own certificate.
- Take `ws` 8.23.4, which fixes four advisories in a tool used only to deploy.
- `make test` fails when the pages name an older draft than its latest release.

## [0.0.4] - 2026-12-29

- Explain that `draft --offline` writes a quoting digest since draft 0.0.61, why
  it does, how to ask for an article instead, and which local model it needs.
- List `--offline` and `--skeleton` in the documentation's flag tables.
- Give Cloudflare up to a minute to serve a new deployment before the deploy
  check fails. It compared the pages at once and failed on the previous ones.
- Give the Homebrew cask its new name, `draftlib`. The command is still `draft`.

### Changed

- The Cloudflare Workers say what they are: `draftlib` is now `draftlib-site` and
  `draftlib-preview` is now `draftlib-site-preview`. The route and the site are
  unchanged.

## [0.0.3] - 2026-12-16

- Correct grounding, provider-limit and privacy claims, document all four
  readers, and label illustrative terminal examples.
- Build the site with the latest verified SSG 0.0.77. Preserve heading and
  accessibility transformations, remove stale generated pages and stop
  inventing sitemap modification dates. Remove placeholder news feeds from
  documentation pages before copying the deployment tree.
- Lock the six existing audit and deployment tools with integrity hashes and
  patched, age-eligible versions. Use locked installs and their native audit.
- Derive Wrangler's version from the package manifest. Disable automatic
  package-manager caching in the credentialed deployment job.
- Verify preview and production deployments against the committed homepage and
  llms.txt bytes, and check CSP, HSTS and nosniff security headers.

Validation: make test passes. Twelve publication-helper contracts execute
204/204 lines. Rendered axe checks report zero violations across 25 pages,
with 111 manual-review cases retained. Lighthouse performance is 97/98/99/99
across the four checked pages; accessibility, best practices and SEO are 100.
These measurements do not establish full WCAG conformance or a speedup.

The preview deployment passes live byte and header checks. Production deploys
from the merged main branch. The generic SSG contact-form requirement remains
reported for the GitHub-links contact page; no form backend is claimed.
The node-domexception deprecation also reproduces with Wrangler 4.168.0 from
commit 087eae1; the updated install introduces no additional warnings.
