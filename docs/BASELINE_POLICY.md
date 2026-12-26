# Decode baseline policy

A golden baseline records observed behavior, including known defects. It is not an architectural oracle. Preserve the historical upstream reproduction separately.

## Capture

Record source commit, language ID, Ghidra version, corpus generator and seed, corpus SHA-256, slot size, and per-slot offset, decoded length and exact disassembly (including rejection). Instruction bytes are reconstructed from the hash-verified corpus at the recorded offset, rather than duplicated in each compressed record. Use FR81 and FR60 First/Fuzz plus FR81 FLDM. Reject missing, duplicate or reordered slots. Keep a reviewable baseline under version control; do not rely solely on expiring CI artifacts.

## Comparison

Compare each slot against the approved baseline without operand normalization that can hide regressions. Retain GNU comparison and constructor coverage independently. Report old/new values and bytes for differences. Fail on any unapproved change, including rejection or length changes.

## Intentional updates

Require a linked finding, rationale, manual or other evidence, focused regression tests and a reviewed old/new difference report. Check both architectures and explicitly justify changed constructor counts. Update baseline and expectations in the same reviewed change as the fix. Never regenerate expected results automatically on CI failure. Preserve history through Git. A baseline change is not proof of semantic correctness.

## Acceptance

Demonstrate detection of FADDs/FSUBs mnemonic swaps, FDIVs operand swaps, FLDM register-list changes, length changes, missing slots and FR60 changes. Require decode checks on PRs, default branch and release tags before publication. P-code tests remain independent.
