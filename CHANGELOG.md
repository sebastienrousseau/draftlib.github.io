# Changelog

## [Unreleased]

- Lock the six existing CI and deployment tools with integrity hashes and
  patched, age-eligible versions. Enforce their native vulnerability audit.
- Use the lockfile for HTML, accessibility and Lighthouse tooling; preserve
  their existing checks and score floors. Remove unused global tool installs.
- Derive Wrangler's version from the package manifest for deployment.
- Track the lockfile instead of ignoring it.

Validation: the locked native audit reports zero vulnerabilities, HTML
validation passes and the production deployment dry run succeeds. The upstream
`node-domexception` deprecation also reproduces with Wrangler 4.168.0 from
commit `087eae1`; the updated install introduces no additional warnings.
Rendered accessibility and Lighthouse checks still require completion. No
website deployment or publication was performed.

- Correct universal grounding, unlimited provider usage and source-privacy
  claims. Show all four readers and label illustrative terminal examples.
- Refactor the post-build source into bounded functions, retain heading and
  accessibility transformations, and stop inventing sitemap modification dates.
  Seven contracts and exact executable-line coverage run in CI.
