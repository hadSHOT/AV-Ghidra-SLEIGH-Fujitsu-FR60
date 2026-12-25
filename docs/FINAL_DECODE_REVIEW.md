# FR-AUD-01.4R final review (in progress)

## 01.4R.10.1 — Branch comparison

Compared `5a4c6e7` against `ghidra-rare` at `126eae13af2ffdcf6a120445bcf8a681400c03c6` on 25 December 2026. GitHub reports 64 commits ahead, zero behind, and 30 changed files: three workflows, nine documentation files, thirteen test source/manifest files and five compressed baseline files. No production `data/`, `src/` or `ghidra_scripts/` changes are listed. `test/DumpSlots.java` is a test-only Java change. This is a scope comparison, not a complete line-by-line correctness review.

CI at 5a4c6e7: Build & Test #65 (51787818783), Decode #44 (51787818676), both successful. Four build configurations, nine unit tests, five golden comparisons with zero changed slots, both constructor identities and four compiled source mutations passed. Gradle cache restore warning HTTP 400 is non-blocking.

## Remaining verification

- 01.4R.10.2: documentation consistency review.
- 01.4R.10.3: read-only release gate rehearsal, positive and negative dependency cases; no release or tag creation.
- 01.4R.10.4: PR gate verification.
- 01.4R.10.5: branch protection verification and configuration subject to available permissions and approval.
- 01.4R.10.6–8: review disposition, final report and resume emulator reproduction.

Default-branch push and actual tagged publication cannot be claimed verified before those events occur. No production semantics are fixed by this stage.

## Documentation and rehearsal implementation

Cross-checked roadmap, changelog, architecture, baseline policy, review register and current workflow definitions. Corrected stale roadmap status and clarified that instruction bytes are reconstructed from the verified corpus. Documentation alignment is complete for this scope; independent full review remains outstanding.

The release rehearsal calls the actual reusable build and decode workflows with read-only permissions. It shares the release asset verification script with publication, tests missing, substituted and extra ZIPs, and checks that a skipped prerequisite blocks a dependent job. This is not a failed-prerequisite execution test. Actual tagged publication and default-branch push remain deferred. Branch protection cannot be inspected or configured through the available GitHub actions interface; manual repository settings verification is required. No release or tag created.
