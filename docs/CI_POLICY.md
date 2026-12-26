# CI resource policy (FR-AUD-01.6R-CI)

Ordinary branch pushes run Lightweight Checks only: Python compilation and unit tests, Bash syntax and YAML parsing. Superseded push checks are cancelled by branch. Heavy workflows are opt-in; no duplicate PR triggers. Tagged release publication remains unchanged.

## Requesting tests

Change .github/ci-request.json with a unique request_id and one profile: light, build, decode, real, full, rehearsal, delay-smoke, delay-full. Commit to the working branch. Controlled CI runs on changes to that file. The same profiles are available through workflow_dispatch once the workflow is on the default branch. The push-triggered light profile relies on the separate Lightweight Checks run; check both results. Manual requests run lightweight checks inside Controlled CI.

The independent delay-smoke and delay-full profiles run only the four-version delay-slot matrix. Run smoke first; full is a separate opt-in request and is not added to the existing full profile. Ordinary pushes remain lightweight.

Full selects build, decode (including emulator) and real binary matrix; rehearsal is separate to avoid duplicate builds. The result job checks selected job outcomes and records the tested commit. Before merge, review successful full and lightweight results for the current HEAD; any later commit invalidates that evidence. Rehearsal is required for release workflow changes. Branch protection is not configured or verified by this policy. Known real binary failures must be investigated, not silently waived.

## Cross toolchain cache

The installed FR30 toolchain is cached by Ubuntu version, architecture, schema version and build script hash. Restore checks installed regular-file hashes, binutils archive hash, GCC target/version and compilation. Invalid restore rebuilds locally; immutable bad cache entries require deletion or key rotation. This is not a full supply-chain attestation or link test. Source archives remain separately cached.

## Evidence and outstanding verification

- a74ca26: Lightweight Checks run 51836967149 passed 12 unit tests and syntax checks; no heavy or PR runs.
- 2d0a25c: Lightweight Checks run 51837463949 and Controlled CI run 51837464066 passed; request job succeeded and five unselected/redundant jobs skipped.
- Heavy profile execution, cache cold/warm behavior, cancellation behavior, manual dispatch and branch protection remain operational verification items. Full verification is required before merge; no release was published.

FR-AUD-01.6R-CI disposition: **COMPLETED WITH DEFERRED VERIFICATION**. At `186711ef30ac96495c988375622e40e4987032e2`, Lightweight Checks [51838427542](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427542) and Controlled CI [51838427597](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427597) succeeded, including request and result jobs; five jobs intentionally skipped. Heavy profiles, cache cold/warm runs, cancellation and manual dispatch remain deferred operational checks. Full CI on current HEAD remains required before merge. Resume FR-AUD-01.6R.5.
