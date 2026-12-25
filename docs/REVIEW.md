# External review register

Review: Claude, 25 December 2026, commit 11dea67. Reproduction confirmed with Ghidra 12.2 and GNU binutils 2.42 (not the CI-pinned 2.45). Six unit tests passed. Upstream CoverageCheck.java independently reproduced 401/408 FR81 and 251/258 FR60. The review did not verify Gradle packaging, release publication or GitHub CI artifacts.

| ID | Severity | Finding | Status |
|---|---|---|---|
| FR-REV-001 | High | Aggregate decode counts miss FADDs/FSUBs mnemonic swaps and FDIVs operand swaps | RESOLVED |
| FR-REV-002 | High | Decode workflow not gated on PR/default branch/release | IMPLEMENTED_OPERATIONAL_VERIFICATION_DEFERRED |
| FR-REV-003 | Medium | Known defects embedded in baseline; intentional fixes require controlled updates | POLICY_DEFINED |
| FR-REV-004 | Medium | Ghidra 12.1.4 absent from build matrix | RESOLVED |
| FR-REV-005 | Low | Stale README, architecture and audit workflow descriptions | RESOLVED |

The review's statement about unchanged Java applies to production Java only: test/DumpSlots.java was modified. FLDM mnemonic reachability does not validate register masks. Follow-up commit 5409882 adds MB91460 manual evidence, including RET:D; no production semantics changed. FR-AUD-01.4 remains completed as reproduction, not as a regression gate.

## Regression hardening evidence

CI run 51780616521 at ea3e154 passed nine unit tests, exact comparison of 855,360 slots, FLDM binary validation and constructor identity checks. Four compiled source mutations were rejected: mnemonic swap (6 slots), operand swap (1), FLDM register display (576), shared FR60 ADD mnemonic (768). FR-REV-001 is resolved for decode regression detection, not P-code correctness.

The decode workflow now runs on PRs targeting ghidra-rare and pushes to ghidra-rare without path filters, and is callable by the release workflow. Publication depends on both build and decode jobs. PR execution and read-only release rehearsal verified at 875d86f (runs 51790399456 and 51790399663). Default-branch push, actual tagged publication and branch protection remain unverified; no release was published.

Build run 51784212132 at 19944dc verified all four Ghidra versions, including 12.1.4/JDK 21. FR-REV-004 is resolved for build compatibility only. Decode run 51784212181 passed all regression checks. FR-REV-005 documentation corrections reviewed for the documented scope. FR-REV-003 policy is defined, but no intentional semantic baseline update has yet been exercised.

Owner approved transition to emulator reproduction on 25 December 2026 with operational verification deferred. Release Rehearsal run 51791361527 passed the controlled failed-step test (outcome failure, passed=false, dependent skipped). This does not establish unhandled job failure behavior. Branch protection, default-branch push and actual tagged publication remain outstanding.
