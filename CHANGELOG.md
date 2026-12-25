# Changelog

Only changes made in this fork are listed. Earlier work belongs to the upstream authors; see [CREDITS.md](CREDITS.md) and [GHIDRA-RARE.md](GHIDRA-RARE.md).

## Unreleased

### Added

- FR-AUD-00 documentation: [roadmap](ROADMAP.md), [upstream baseline](docs/UPSTREAM_BASELINE.md), [architecture](docs/ARCHITECTURE.md), [audit register](docs/AUDIT.md), [validation method](docs/VALIDATION.md), [references](docs/REFERENCES.md), and this changelog.

### Changed

- README: fork purpose, FR60/FR81/FR81S status, known limitations and documentation links.

FR-AUD-00 made no executable code, language definition, test or CI change.

### FR-AUD-01 (in progress)

- Build matrix for Ghidra 12.0, 12.0.4 and 12.2 with matching JDKs, explicit SLEIGH compilation and packaged SLA verification.
- Local tag-only release workflow; branch builds upload artifacts without publishing releases.
- Strict decode comparison, pinned GNU binutils 2.45 reference build, full-tree constructor reports, separate exhaustive FLDM corpus and utility regression tests.
- Reproduced expanded constructor counts: FR81 401/408 and FR60 251/258. No instruction semantics changed.
