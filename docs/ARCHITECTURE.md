# Architecture (baseline and current CI)

This describes what exists. No future structure is proposed here.

## FR60 and FR81

FR81 is not an independent specification: it includes the FR60 core with `FR81_EXTENSION` defined and adds `fr81ext.sinc`. The define adds FPU token fields, changes the special register list (BP, FCR, ESR, DBR) and removes the four coprocessor instructions. `fr81.slaspec` also declares FR0-FR15 and uses different register offsets.

```mermaid
flowchart LR
  core["Shared core: fr60.sinc"] --> fr60["FR60 language"]
  core --> fr81["FR81 language"]
  cop["COPOP, COPLD, COPST, COPSV (ifndef FR81_EXTENSION)"] --> fr60
  ext["fr81ext.sinc"] --> fr81
```

## SLEIGH dependencies

```mermaid
flowchart TD
  a["fr60.slaspec"] --> core["fr60.sinc"]
  b["fr81.slaspec (defines FR81_EXTENSION)"] --> core
  b --> ext["fr81ext.sinc"]
  a --> asla["fr60.sla"]
  b --> bsla["fr81.sla"]
```

## Language definitions and specifications

```mermaid
flowchart LR
  ld["fr60.ldefs"] --> l60["fr60:BE:16:default"]
  ld --> l81["fr81:BE:16:default"]
  l60 --> s60["fr60.sla"]
  l81 --> s81["fr81.sla"]
  l60 & l81 --> p["Processor spec: fr60.pspec"]
  l60 & l81 --> c["Compiler spec fcc911: fr60.cspec"]
  l60 & l81 --> d["DWARF: fr60.dwarf"]
```

- Registration: both languages are declared in `fr60.ldefs`.
- Processor spec: program counter and I/O symbol names.
- Compiler spec: default prototype `fcc911` (R4-R7, then stack; return in R4 or R4:R5) and `syscall`.
- Opinions: ELF machine 84 selects FR60; a DVRP loader entry.
- Patterns: applied to `fr60:BE:16:default` only.

## Register model

R0-R12, AC (R13), FP (R14), SP (R15); PC, RP, SSP, USP, MDH, MDL, PS, TBR; FR81 adds BP, FCR, ESR, DBR, FR0-FR15. CCR and other PS bits are separate one-byte registers, packed into PS before reads and unpacked after writes.

## Java components

```mermaid
flowchart TD
  loader["DVRPFirmwareLoader"] -->|"fixed: fr60, fcc911"| prog["Ghidra program"]
  an["fr60Analyzer (stub, never applies)"]
  s1["ResolveUTronSyscallsScript (FR60 check)"] --> prog
  s2["LoadInternalMaskRomScript"] --> prog
```

Generic: the SLEIGH core, ldefs, cspec, DWARF, ELF opinion, tests. Tied to the original PlayStation PSX purpose: DVRP loader and its opinion, mask ROM script, probably the pspec peripheral symbols. The uITRON resolver is not PlayStation-specific but supports FR60 only.

## Build and test

```mermaid
flowchart LR
  tag["Validated release tag"] --> build["Build matrix: four Ghidra versions"]
  tag --> decode["Reusable decode gate: 12.2"]
  pr["PR / default branch / working branch push"] --> decode
  build --> publish["Publish four ZIPs and SHA256SUMS"]
  decode --> publish
  decode --> golden["GNU comparison, golden slots, identity, FLDM, mutations"]
  local["Upstream test suite"] --> emu["Emulator and real binaries: reproduction pending"]
```

Build CI compiles and verifies both packaged SLA files. Decode CI runs the regression suite on Ghidra 12.2. Release requires both gates; tagged execution and branch protection remain unverified.

| Test | Checks | Does not check |
|---|---|---|
| `compare.py` with `gen_corpus.py`, `DumpSlots.java` | Both languages against GNU fr30 where applicable | Independent FR81-specific semantics |
| `golden_decode.py`, `constructor_coverage.py`, `mutate_decode.sh` | Exact baseline, identity and compiled decode mutations | Architectural correctness, P-code |
| `CoverageCheck.java` | Constructors can be reached by some encoding | Correctness |
| `EmuCheck.java`, `emu_tests.py` | 9 integer, shift, load and store cases | Branches, delay slots, stack, carry chains, division, FPU, exceptions |
| `RealCheck.java` | Import, decode and decompile without errors | Meaning of the output |

## Boundaries

| Layer | Belongs here | Where it is now |
|---|---|---|
| ISA | Encodings, semantics, architectural registers | `.sinc`, `.slaspec` |
| Ghidra processor extension | Language, compiler and DWARF specs, analyzers | `data/`, `src/` |
| MCU hardware profile | Memory map, peripherals, vectors of a device | Partly in `fr60.pspec` and the DVRP loader |
| Firmware research | Findings about one product | Outside this repository |
