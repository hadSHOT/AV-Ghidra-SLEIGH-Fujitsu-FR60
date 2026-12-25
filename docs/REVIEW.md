# External review register

Review: Claude, 25 December 2026, commit 11dea67. Reproduction confirmed with Ghidra 12.2 and GNU binutils 2.42 (not the CI-pinned 2.45). Six unit tests passed. Upstream CoverageCheck.java independently reproduced 401/408 FR81 and 251/258 FR60. The review did not verify Gradle packaging, release publication or GitHub CI artifacts.

| ID | Severity | Finding | Status |
|---|---|---|---|
| FR-REV-001 | High | Aggregate decode counts miss FADDs/FSUBs mnemonic swaps and FDIVs operand swaps | OPEN |
| FR-REV-002 | High | Decode workflow not gated on PR/default branch/release | OPEN |
| FR-REV-003 | Medium | Known defects embedded in baseline; intentional fixes require controlled updates | POLICY_DEFINED |
| FR-REV-004 | Medium | Ghidra 12.1.4 absent from build matrix | OPEN |
| FR-REV-005 | Low | Stale README, architecture and audit workflow descriptions | OPEN |

The review's statement about unchanged Java applies to production Java only: test/DumpSlots.java was modified. FLDM mnemonic reachability does not validate register masks. Follow-up commit 5409882 adds MB91460 manual evidence, including RET:D; no production semantics changed. FR-AUD-01.4 remains completed as reproduction, not as a regression gate.
