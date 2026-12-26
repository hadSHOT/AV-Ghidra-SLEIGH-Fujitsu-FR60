# Validation methodology

Planned method. Nothing in this file is a statement that validation has passed.

## Rules

1. The expected value comes from the manufacturer manual (with section number) or from hardware, never from the implementation under test.
2. Claimed, reproduced and unverifiable results are reported separately.
3. A decompiler that does not fail is not evidence of correct semantics.
4. Constructor reachability is not ISA completeness.

## Checks

| Area | Method | Pass condition |
|---|---|---|
| Instruction decoding | Manual-derived byte vectors | Expected mnemonic; reserved encodings rejected |
| Opcode coverage | Manual instruction list to constructor map | Every instruction accounted for |
| Operand decoding | Minimum, maximum, sign boundary, every register field | Exact operands |
| Instruction length | Per encoding and in a sequence | Exact length |
| Register effects | P-code emulation from a poisoned initial state | Expected registers change, others do not |
| Flag effects | Boundary operands with carry in 0 and 1 | N, Z, V, C as specified |
| Memory effects | Watch address, size, byte order, order of accesses | Exact match |
| Control flow | Taken and not taken; forward and backward | Target, fall-through, RP |
| Delay slots | Slot modifies the condition, target register or RP | Manual behaviour |
| P-code semantics | Emulator tests plus review against the P-code reference | All above; no unintended user op |
| ABI | Binaries from a known compiler | Parameters and returns recovered |
| Exception handling | Vector fetch, stacking, RETI, mode switch | Manual behaviour |
| FPU | IEEE 754 zeros, infinities, NaN, denormals, rounding | Manual behaviour |
| Regression | All tests on both languages for every change | No FR60 change unless intended |
| Real firmware | Undefined bytes, bad instructions, call targets, manual sampling | Report; firmware is not committed |

A test must be shown to fail against a deliberately wrong expectation or the unfixed code.

## Coverage matrix

Statuses per instruction: implementation (`absent`, `partial`, `present`), decoding, semantics (`unverified`, `verified`, `defective`, `limited`), tests (`none`, `partial`, `full`). It starts at group level; FR-AUD-02 and FR-AUD-03 expand it to one row per instruction.

| Group | CPU | Implementation | Decoding | Semantics | Existing upstream emulator tests |
|---|---|---|---|---|---|
| Data transfer: LD, LDUH, LDUB, ST, STH, STB | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | LD/ST @Rj only |
| Direct addressing: DMOV, DMOVH, DMOVB | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| Moves: MOV, LDI:8/20/32, XCHB, EXT* | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | LDI:8 as setup only |
| Add, subtract, compare | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | ADD, ADD2, ADDN2, CMP2 |
| Logic and bit operations | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| Multiply and divide | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| Shifts | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | LSL2, LSR2, ASR2 |
| Branches, calls, returns, delay slots | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| Stack: LDM, STM, ENTER, LEAVE, ADDSP | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| PS and CCR: ANDCCR, ORCCR, STILM, MOV PS | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| INT, INTE, RETI | Both | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| LDRES, STRES | FR60 only; FR81 decodes them by mistake (FR-DEF-019) | Present for FR60; must be absent for FR81 | Not validated here | Defects or questions: see audit; not validated | No |
| Coprocessor | FR60 | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| BP-relative, LCALL, SRCH* | FR81 | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| FPU moves, loads, stores, FLDM, FSTM | FR81 | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |
| FPU arithmetic, compare, convert, FBcc | FR81 | Present; completeness unverified | Not validated here | Defects or questions: see audit; not validated | No |


## FR-AUD-01.4 — Decode reproduction (Ghidra 12.2)

Verified CI: [run 51662002345](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51662002345), commit `10b6d4c5ae22d00fd9ee5655d9998693b876b557`. GNU binutils 2.45 FR30, seed 1, six-byte slots. Both language builds and all four decode comparisons passed.

| Metric | FR60 first | FR60 fuzz | FR81 first | FR81 fuzz |
|---|---:|---:|---:|---:|
| Slots | 196608 | 100000 | 196608 | 100000 |
| Both decode | 192882 | 98100 | 193098 | 98202 |
| Exact normalized text | 192882 | 98092 | 192690 | 97979 |
| Modulo-normalized text | 192882 | 98100 | 192690 | 97987 |
| Unknown reference operand | 0 | 0 | 408 | 215 |
| Unexplained mismatch | 0 | 0 | 0 | 0 |
| Ghidra only | 0 | 0 | 1143 | 566 |
| Reference only | 1020 | 512 | 804 | 410 |
| Both reject | 2706 | 1388 | 1563 | 822 |

FR81 first exact-match and Ghidra-only counts reproduce the published upstream values. Additional counts and FR81 fuzz expectations are observed local CI baselines, not independent architectural truth. The initial strict comparator incorrectly equated exact matches with both-decode counts for FR81 first. GNU FR30 prints unknown operands for certain FR81 system-register instructions; classification requires equal lengths and matching normalized text except for explicit unknown operands corresponding to BP, FCR, ESR or DBR. These cases are not counted as matches. Neither decoder-only cases nor unknown operands establish ISA correctness.

The legacy comparator's semantic metric means text normalization, not P-code execution. The strict comparator rejects missing or duplicate slots and fails on unexplained differences or baseline count changes. Aggregate counts do not guarantee per-slot regression equivalence. JSONL evidence includes slot bytes and both decoder outputs for non-normalized both-decode differences.

[Evidence artifact](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51662002345/artifacts/17798782432) (21 files; 6075445 bytes). Artifact retention is controlled by GitHub. Constructor reachability, independent FR81 encoding verification and P-code execution remain separate outstanding checks.

## FR-AUD-01.4 — Full constructor reachability

[CI run 51743543896](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51743543896) succeeded at commit `35b69282fdb98e254bf602fc9dc1399e3783c2dd`. Root-only coverage was not comparable to upstream; the full ConstructState tree is now measured using table name and constructor ID. Root hit accounting remains independently checked.

| Language | Total | First/Fuzz union | Additional FLDM | Expanded union |
|---|---:|---:|---:|---:|
| FR81 | 408 | 398 | 3 | 401 |
| FR60 | 258 | 251 | 0 | 251 |

The expanded counts match upstream numerically, not necessarily its exact methodology. The additional FR81 corpus exhausts four first words 07DC–07DF and all 65536 second words, with zero padding in six-byte slots (262144 slots). Original corpus counts are gated separately. All three binary corpora have SHA-256 manifests. The seven remaining unobserved constructors correspond to ADD, ADDN, CMP signed immediate aliases, LSL, LSR, ASR immediate aliases and CC RA (fr60.sinc lines 359, 392, 436, 702, 736, 770, 331). Formal shadowing proof remains outstanding. FLDM reachability does not resolve FR-DEF-001 or establish P-code correctness.

## FR-AUD-01.4R — Regression hardening evidence

Verified at `19944dc`: [Build & Test #58](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51784212132) and [Decode #37](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51784212181). All four builds passed (12.0, 12.0.4, 12.1.4 with JDK 21; 12.2 with JDK 25). Ghidra 12.1.4 reported Java minimum 21, OpenJDK 21.0.13.1 and Gradle 9.9.4. Packaging verified both SLA files. Runtime compatibility on older versions remains untested. Gradle cache restore returned HTTP 400 without failing either workflow.

The Ghidra 12.2 gate passed nine unit tests, exact comparison of 855,360 slots (FR60 first/fuzz and FR81 first/fuzz/FLDM), structural validation of all 262,144 FLDM slots, and exact constructor identity (FR60 251/258, FR81 401/408). All five golden comparisons reported zero changed slots. Compiled source mutations were rejected: FADDs/FSUBs (6), FDIVs operands (1), FLDM register display (576), FR60 ADD mnemonic (768). Length and lost-slot mutations are utility-level tests, not compiled source mutations. Golden files preserve observed behavior including known defects; they are not an architectural oracle. See [baseline policy](BASELINE_POLICY.md).

PR and default-branch triggers and reusable release decode gate are configured; working-branch push is verified. PR/default-branch execution, branch protection and tagged release execution remain pending. No release was published. Emulator and real-binary reproduction remain outstanding.

### Final decode regression disposition

At 389acfb all five push/PR/rehearsal workflows passed (51791359317, 51791359260, 51791361577, 51791361541, 51791361527). The controlled failed-step scenario verified outcome=failure, passed=false and dependent skipped. Actual tagged publication, default-branch push, branch protection and unhandled failed-job behavior remain unverified. Owner approved deferral on 25 December 2026; emulator reproduction resumes independently.

## FR-AUD-01.5 emulator reproduction

Ghidra 12.2, JDK 25 and verified GNU binutils 2.45 reproduced all nine upstream shared-core cases for each language at 4c0e00c. Push 51796317585, PR 51796325809 and rehearsal 51796325871 passed: 18 positive cases per run and two expected ADD failures (R0=c, want d). Twelve utility tests passed per run; all five decode corpora remained unchanged. This is limited shared-core reproduction, not complete ISA or FR81S hardware validation.

The follow-up semantic mutation harness changes only register ADD's result expression from addition to subtraction in a temporary source copy, for each language. It requires unchanged first-word corpus decode, exact ADD mismatch (fffffffe vs c), eight unaffected cases, byte-identical restored SLA and nine restored positive cases. These checks passed in all three CI runs listed below. Toolchain symlinks are now outside evidence; version output is retained. The previous artifact was 20009386 bytes; the optimized size is 10869155 bytes. A 180-second process timeout is not a per-instruction budget.

### Final emulator disposition (2026-12-25)

Owner approved closure of FR-AUD-01.5 after commit c8b5201: push decode 51801518004, PR decode 51801523056 and rehearsal 51801523125 all succeeded. Each run reproduced 18 positive cases, two expectation mutations, two semantic ADD mutations and 18 restored positive cases; 72 case executions per run, 216 total, no unexpected failures. Both first-word decode corpora remained identical during semantic mutation; restored SLA hashes matched. All five normal decode corpora were unchanged and 12 utility tests passed per run. Artifact size fell from 20009386 to 10869155 bytes (45.68%). Owner-supplied ZIP decode-reproduction-12.2(6).zip passed CRC verification, contained no tools directory entries, and both semantic-mutation and restored reports matched expected results. FR-AUD-01.5 is complete; known ISA defects and hardware validation remain open.

## FR-AUD-01.6R-CI — Resource optimization

See [CI policy](CI_POLICY.md) for verified runs 51836967149, 51837463949 and 51837464066 and remaining operational checks. Earlier automatic PR/default-branch decode trigger descriptions are historical and superseded by this policy. Strict test expectations remain unchanged.

FR-AUD-01.6R-CI disposition: **COMPLETED WITH DEFERRED VERIFICATION**. At `186711ef30ac96495c988375622e40e4987032e2`, Lightweight Checks [51838427542](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427542) and Controlled CI [51838427597](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60/actions/runs/51838427597) succeeded, including request and result jobs; five jobs intentionally skipped. Heavy profiles, cache cold/warm runs, cancellation and manual dispatch remain deferred operational checks. Full CI on current HEAD remains required before merge. Resume FR-AUD-01.6R.5.

## FR-AUD-01.6R.6.4 — Delay-slot batch execution optimization

Implementation status: **IMPLEMENTED; GHIDRA VERIFICATION PENDING**.

- Each language batch imports a flat directory of separately padded raw binaries into a disposable project with auto-analysis disabled. The post-script selects the exact job by program name and language, preserving fixture entry order and independent listings/CFGs. The same evidence writer supports the original single-program invocation.
- Full retains all 331 fixtures and 597 language/fixture pairs (266 FR60 + 331 FR81), with one TSV per pair. Its two headless launches replace 597 launches per version (8 instead of 2,388 across four versions). Smoke selects all 11 hand-written fixtures plus four generated integer/FPU conditional cases, for 27 pairs. It validates only that subset; it does not substitute for full.
- Evidence: `cases/manifest.json`, `jobs.tsv`, language-specific job lists and raw images, `evidence/*.tsv`, `logs/fr60.log`, `logs/fr81.log`, `batch-runs.tsv` (target count, wall time and process status) and strict `report.json`. Missing, extra, malformed or architecturally inconsistent TSVs still fail the gate; a script or headless failure fails even when reports exist. The original validator and golden fixtures are unchanged.
- Batch timeout defaults to 30 minutes per language in smoke, 120 minutes in full. Override with a positive `BATCH_TIMEOUT_SECONDS`. This replaces the old 180-second per-process timeout, not a per-fixture budget.
- Local tests exercise the runner with a simulated headless process (full and smoke counts, manifest/byte equality, negative controls for missing/extra results and process/script errors). They are not Java compilation, Ghidra runtime or architectural execution evidence.

Run against an installed extension locally:

```bash
bash test/reproduce-delay-slot.sh /tmp/fr-delay-smoke smoke
bash test/reproduce-delay-slot.sh /tmp/fr-delay-full full
```

On GitHub, request `delay-smoke` through Controlled CI first, then `delay-full` after reviewing smoke evidence on Ghidra 12.0, 12.0.4, 12.1.4 and 12.2. Do not waive a real discrepancy. Confirm the number of TSVs and the two batch records per version, record measured time and compare representative evidence against the previous individual runner using the retained single-program script mode. No runtime, performance or P-code execution verification is claimed until these checks complete.
