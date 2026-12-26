# Roadmap

FR81/FR81S is the primary development target. Preserve FR60 compatibility through shared-core regression tests; defer the exhaustive FR60 audit until after FR81 validation. FR81S compatibility remains subject to validation.

Confirmed Critical defects (FR-DEF-001..003, FR-DEF-013) may be scheduled into FR-AUD-10 early, right after FR-AUD-01, without waiting for the full audit.

| Stage | Name | Status |
|---|---|---|
| FR-AUD-00 | Baseline & Architecture Audit | COMPLETED |
| FR-AUD-01 | Build & Test Reproduction | IN PROGRESS |
| FR-AUD-02 | FR60 Instruction Coverage | DEFERRED |
| FR-AUD-03 | FR81 Instruction Coverage | PLANNED |
| FR-AUD-04 | Opcode & Encoding Validation | PLANNED |
| FR-AUD-05 | P-code Semantic Audit | PLANNED |
| FR-AUD-06 | Registers & Processor Flags | PLANNED |
| FR-AUD-07 | FPU, MPU, Exceptions & Interrupts | PLANNED |
| FR-AUD-08 | ABI & Calling Convention | PLANNED |
| FR-AUD-09 | Automated Test Expansion | PLANNED |
| FR-AUD-10 | Defect Remediation | PLANNED |
| FR-AUD-11 | MB9159x Firmware Validation | PLANNED |
| FR-AUD-12 | MB9157x Firmware Validation | DEFERRED |
| FR-AUD-13 | Stable Release Preparation | PLANNED |

## FR-AUD-00: Baseline & Architecture Audit

- Goal: Fix the baseline and document it.
- Scope boundary: Documentation only.
- Dependencies: None.
- Deliverables: README, roadmap, changelog, docs/.
- Exit criteria: PR reviewed; no code or CI changes.

## FR-AUD-01: Build & Test Reproduction

- Goal: Build with Ghidra 12.2 and run the upstream suite.
- Scope boundary: No semantic fixes.
- Dependencies: 00.
- Deliverables: Logs, versions, reproduced figures.
- Exit criteria: Each upstream figure marked reproduced or not, with reason.

| Substage | Status |
|---|---|
| FR-AUD-01.1 Baseline & Development Priorities | COMPLETED |
| FR-AUD-01.2 Build Environment & Toolchain | COMPLETED |
| FR-AUD-01.3 Extension Build & SLEIGH Compilation | COMPLETED |
| FR-AUD-01.4 Instruction Decode & Coverage Tests | COMPLETED |
| FR-AUD-01.4R Decode Regression Hardening | COMPLETED WITH DEFERRED VERIFICATION |
| FR-AUD-01.5 P-code Emulator Tests | COMPLETED |
| FR-AUD-01.6 Real Binary Analysis Tests | IN PROGRESS |
| FR-AUD-01.7 Reproduction Report & Review | PLANNED |

Build evidence: [CI run 51649727360](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51649727360), commit `e52f38e`. Ghidra 12.2/JDK 25 and 12.0, 12.0.4/JDK 21 passed explicit FR60 and FR81 SLEIGH compilation, extension packaging, byte-for-byte SLA verification and artifact upload. Historical run produced three artifacts. At 19944dc all four matrix builds passed, including 12.1.4/JDK 21 (run 51784212132). This is build evidence, not instruction correctness evidence.

Release policy: branch pushes, PRs and manual builds produce artifacts only. Version tags matching `ghidra-rare-vMAJOR.MINOR.PATCH` (optionally `-alpha.N`, `-beta.N`, `-rc.N`) trigger the local release workflow, which requires ancestry on ghidra-rare and successful builds plus the reusable decode gate. Publication is not yet exercised; semantic test gates must be added before stable release. No scheduled publication.

### FR-AUD-01.4R: Decode Regression Hardening

External review of commit 11dea67 (25 December 2026) confirmed reproduction but identified regression gaps. Complete this stage before resuming 01.5.

| Substage | Deliverable | Status |
|---|---|---|
| 01.4R.1 | Review register | COMPLETED |
| 01.4R.2 | Baseline policy | COMPLETED |
| 01.4R.3 | Golden FR81/FR60 decode baseline | COMPLETED |
| 01.4R.4 | Strict per-slot comparison | COMPLETED |
| 01.4R.5 | Mutation and negative tests | COMPLETED |
| 01.4R.6 | Coverage and FLDM unit tests | COMPLETED |
| 01.4R.7 | PR, default branch and release gates | IMPLEMENTED / OPERATIONAL VERIFICATION DEFERRED |
| 01.4R.8 | Ghidra 12.1.4 compatibility build | COMPLETED |
| 01.4R.9 | Documentation alignment | COMPLETED |
| 01.4R.10 | Final CI and review | COMPLETED WITH DEFERRED VERIFICATION |

Exit criteria disposition: FR-REV-001 resolved; FR-REV-002 implemented with operational verification deferred by owner approval on 25 December 2026. Branch protection, default-branch push and actual tagged publication remain outstanding before stable release. No semantic fixes in this stage. See docs/REVIEW.md and docs/BASELINE_POLICY.md.

## FR-AUD-02: FR60 Instruction Coverage

- Goal: Map every FR60 manual instruction to a constructor.
- Scope boundary: Presence only.
- Dependencies: 01, FR60 manual.
- Deliverables: FR60 matrix.
- Exit criteria: Every instruction listed with implementation status.

## FR-AUD-03: FR81 Instruction Coverage

- Goal: Same for FR81.
- Scope boundary: Presence only.
- Dependencies: 01, FR81 manual.
- Deliverables: FR81 matrix.
- Exit criteria: Every instruction listed; removed FR60 instructions identified.

## FR-AUD-04: Opcode & Encoding Validation

- Goal: Verify opcodes, operands, lengths, reserved encodings.
- Scope boundary: Decoding only.
- Dependencies: 03 for FR81; 02 for exhaustive FR60 coverage. Shared-core regression checks remain required.
- Deliverables: Manual-derived test vectors.
- Exit criteria: All matrix rows have a decoding status.

## FR-AUD-05: P-code Semantic Audit

- Goal: Verify effects, flags, control flow, delay slots.
- Scope boundary: Integer and control instructions.
- Dependencies: 04.
- Deliverables: Emulator tests, findings.
- Exit criteria: All rows have a semantic status.

## FR-AUD-06: Registers & Processor Flags

- Goal: Verify PS, CCR, ILM, SSP/USP, special registers.
- Scope boundary: Register model.
- Dependencies: 03 for FR81; 02 for exhaustive FR60 coverage.
- Deliverables: Register specification and findings.
- Exit criteria: Each register and bit field traced to a manual section.

## FR-AUD-07: FPU, MPU, Exceptions & Interrupts

- Goal: Verify FPU semantics, traps, interrupts, MPU.
- Scope boundary: Architecture level, not peripherals.
- Dependencies: 03, 06.
- Deliverables: Tests and findings.
- Exit criteria: Every item verified or recorded as limitation.

## FR-AUD-08: ABI & Calling Convention

- Goal: Verify cspec, DWARF, float arguments.
- Scope boundary: Toolchain ABI.
- Dependencies: 06, compiler evidence.
- Deliverables: ABI note, test binaries.
- Exit criteria: Each cspec rule has evidence.

## FR-AUD-09: Automated Test Expansion

- Goal: Regression suite for FR60 and FR81.
- Scope boundary: Tests and test CI.
- Dependencies: 04-08 (incremental).
- Deliverables: Tests.
- Exit criteria: Every confirmed defect has a failing-then-passing test.

## FR-AUD-10: Defect Remediation

- Goal: Fix confirmed defects in small PRs.
- Scope boundary: Code changes; language IDs unchanged.
- Dependencies: Finding confirmed with test; 01.
- Deliverables: Fixes.
- Exit criteria: No open Critical/High defects; FR60 regression passes.

## FR-AUD-11: MB9159x Firmware Validation

- Goal: Validate on FR81S firmware.
- Scope boundary: Does not modify or gate the Mazda reverse-engineering project.
- Dependencies: 01; critical fixes.
- Deliverables: Anonymised validation report.
- Exit criteria: Report with decode and analysis results.

## FR-AUD-12: MB9157x Firmware Validation

- Goal: Second FR81S validation target.
- Scope boundary: Starts only when explicitly scheduled.
- Dependencies: 11.
- Deliverables: Validation report.
- Exit criteria: Same as FR-AUD-11.

## FR-AUD-13: Stable Release Preparation

- Goal: Release an own build and offer fixes upstream.
- Scope boundary: Packaging and CI review.
- Dependencies: 09-11.
- Deliverables: Release, upstream PRs.
- Exit criteria: Tests pass on supported Ghidra versions.

### FR-AUD-01.5: Emulator reproduction status

| Step | Scope | Status |
|---|---|---|
| 01.5.1 | Audit | COMPLETED |
| 01.5.2 | GNU toolchain | VERIFIED |
| 01.5.3 | Strict result validation | VERIFIED |
| 01.5.4 | FR81 nine cases | VERIFIED |
| 01.5.5 | FR60 nine cases | VERIFIED |
| 01.5.6 | Negative control and semantic source mutation | VERIFIED |
| 01.5.7 | Reusable gate and artifact optimization | VERIFIED |
| 01.5.8 | Validation report | COMPLETED |

### FR-AUD-01.6: Real Binary Analysis Tests

| Step | Scope | Status |
|---|---|---|
| 01.6.1 | Audit upstream sample and analysis pipeline | IN PROGRESS |
| 01.6.2 | Reproduce pinned GCC/newlib toolchain and sample provenance | PLANNED |
| 01.6.3 | Build six Lua/zlib ELF samples | PLANNED |
| 01.6.4 | Ghidra ELF import, analysis and decompilation | PLANNED |
| 01.6.5 | Strict address-level GNU comparison and result validation | PLANNED |
| 01.6.6 | CI integration and evidence | PLANNED |
| 01.6.7 | Reproduction report and limitations | PLANNED |

The upstream ELF loader selects FR60 for machine 84. These samples do not establish FR81-specific or FR81S firmware compatibility. Preserve upstream reproduction separately from any later FR81 raw-import experiment.

### FR-AUD-01.6R-CI: CI Resource Optimization

See [CI policy](docs/CI_POLICY.md). Trigger optimization, lightweight checks and light request verified. Heavy profiles, cache and concurrency implemented; operational verification pending. Full CI on current HEAD remains required before merge.

FR-AUD-01.6R-CI disposition: **COMPLETED WITH DEFERRED VERIFICATION**. At `186711ef30ac96495c988375622e40e4987032e2`, Lightweight Checks [51838427542](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427542) and Controlled CI [51838427597](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427597) succeeded, including request and result jobs; five jobs intentionally skipped. Heavy profiles, cache cold/warm runs, cancellation and manual dispatch remain deferred operational checks. Full CI on current HEAD remains required before merge. Resume FR-AUD-01.6R.5.

### FR-AUD-01.6R.6.4: Batch Execution Optimization

Status: **IMPLEMENTED; GHIDRA VERIFICATION PENDING**. Two language batches per version; smoke 27 pairs, full 597 pairs without fixture or golden changes. See [validation](docs/VALIDATION.md#fr-aud-016r64--delay-slot-batch-execution-optimization). Next: four-version smoke, then full and representative single/batch evidence parity.
