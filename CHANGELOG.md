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

### FR-AUD-01.4R — Decode regression hardening

- Version-controlled compressed golden decode records and manifest for both languages (855,360 slots), exact per-slot comparison and difference reports.
- Four compiled source mutations, FLDM binary structure checks and constructor identity regression tests; nine unit tests pass.
- Decode CI on PR/default-branch pushes and reusable release gate; publication requires build and decode success.
- Restored Ghidra 12.1.4/JDK 21 build and fourth required release package. All four builds verified at 19944dc; runtime and release verification remain pending.
- External review register and controlled baseline update policy. No production instruction semantics changed.

- Completed decode regression hardening with owner-approved deferred operational verification; PR and read-only release rehearsal passed, including controlled failed-step blocking. Resumed FR-AUD-01.5. No production semantics changed.

- Reproduced nine shared-core emulator cases for each language and verified strict negative controls in push, PR and rehearsal CI at 4c0e00c. Added semantic-only ADD mutation and SLA restoration checks, and moved toolchain symlinks outside evidence. Follow-up CI pending.

- Completed FR-AUD-01.5 after successful push, PR and rehearsal CI at c8b5201; verified semantic ADD mutation rejection, SLA restoration and optimized evidence (10869155 bytes). Started FR-AUD-01.6 real binary reproduction audit. No production semantics changed.

### FR-AUD-01.6R-CI

- Replaced automatic heavy push/PR checks with opt-in profiles, lightweight push checks and controlled request commits. Verified lightweight and request runs at 2d0a25c. Added installed cross-toolchain cache and selected-job result gate; operational verification pending. See [CI policy](docs/CI_POLICY.md).

FR-AUD-01.6R-CI disposition: **COMPLETED WITH DEFERRED VERIFICATION**. At `186711ef30ac96495c988375622e40e4987032e2`, Lightweight Checks [51838427542](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427542) and Controlled CI [51838427597](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427597) succeeded, including request and result jobs; five jobs intentionally skipped. Heavy profiles, cache cold/warm runs, cancellation and manual dispatch remain deferred operational checks. Full CI on current HEAD remains required before merge. Resume FR-AUD-01.6R.5.
