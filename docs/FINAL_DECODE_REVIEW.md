# FR-AUD-01.4R final review (completed with deferred verification)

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

## CI evidence at 875d86f

Push build 51790393902 and decode 51790393897 passed. PR #2 build 51790400709 and decode 51790399456 passed. Release Rehearsal 51790399663 passed all four builds, reusable decode, shared asset verification and three negative asset checks. The skipped prerequisite and dependent job were both skipped as expected. All three decode runs passed nine unit tests, five unchanged golden corpora, both constructor identities and four source mutations (6/1/576/768 slots). Gradle cache HTTP 400 and initial GNU archive cache miss were non-blocking.

Follow-up 76eb127 adds a deliberately failing step with continue-on-error, asserts its failure outcome and verifies an explicit false gate output blocks a dependent job. This is a controlled failure simulation, not proof of an unhandled failed job in the production release workflow. CI pending. Actual default-branch push, tagged release and branch protection remain unverified.

## Final disposition

At 389acfb, push runs 51791359317 and 51791359260, PR runs 51791361577 and 51791361541, and rehearsal 51791361527 all passed. Nine unit tests per decode run, five unchanged corpora, both constructor identities and four source mutations passed. The deliberate step returned exit 1, outcome failure, passed=false and dependent skipped. The owner approved deferral of operational checks on 25 December 2026 and resumption of FR-AUD-01.5. No actual release, default-branch push, branch protection verification or unhandled job failure test is claimed. These remain release-readiness follow-ups.
