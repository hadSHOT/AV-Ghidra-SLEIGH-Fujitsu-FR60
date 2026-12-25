# Audit register

Stage FR-AUD-00. Baseline commit `cc91ae7f3085f2e64f9ce07a1038fd4b8ed5d477`. Line numbers refer to that commit.

Evidence comes from reading the source and, where marked "Reproduced", from compiling both `.slaspec` files with the Sleigh compiler bundled in `pypcode` 4.1.0 and translating individual encodings. This is not Ghidra itself and is not a hardware oracle. Findings were then checked against the FR81 Family Programming Manual CM71-00105-1E ("Manual N.N" is a section number). Shared-core findings were also checked against the FR Family manual CM71-00101-5E (see the table below). Semantic findings were additionally run through a small P-code interpreter kept outside the repository.

Statuses: `OPEN`, `NEEDS_INVESTIGATION`, `CONFIRMED`, `ACCEPTED_LIMITATION`, `RESOLVED`, `REJECTED`.

Finding IDs `FR-AUD-001` (three digits) are questions; roadmap stages `FR-AUD-01` (two digits) are stages.

## Components

| ID | Component | Path | Scope |
|---|---|---|---|
| CMP-001 | FR60 entry specification | [`data/languages/fr60.slaspec`](../data/languages/fr60.slaspec) | FR60 |
| CMP-002 | FR81 entry specification | [`data/languages/fr81.slaspec`](../data/languages/fr81.slaspec) | FR81 |
| CMP-003 | Core instruction set | [`data/languages/fr60.sinc`](../data/languages/fr60.sinc) | Shared |
| CMP-004 | FR81 extension (FPU, BP-relative, LCALL, SRCH) | [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc) | FR81 |
| CMP-005 | Language definitions | [`data/languages/fr60.ldefs`](../data/languages/fr60.ldefs) | Shared |
| CMP-006 | Processor specification | [`data/languages/fr60.pspec`](../data/languages/fr60.pspec) | Shared; MCU-specific content |
| CMP-007 | Compiler specification | [`data/languages/fr60.cspec`](../data/languages/fr60.cspec) | Shared |
| CMP-008 | DWARF register mapping | [`data/languages/fr60.dwarf`](../data/languages/fr60.dwarf) | Shared |
| CMP-009 | Importer opinions | [`data/languages/fr60.opinion`](../data/languages/fr60.opinion) | ELF: generic; DVRP: PlayStation |
| CMP-010 | Function start patterns | [`data/patterns/`](../data/patterns/) | FR60 only |
| CMP-011 | DVRP firmware loader | [`src/main/java/fr60/DVRPFirmwareLoader.java`](../src/main/java/fr60/DVRPFirmwareLoader.java) | PlayStation |
| CMP-012 | Function analyzer (stub) | [`src/main/java/fr60/fr60Analyzer.java`](../src/main/java/fr60/fr60Analyzer.java) | Generic template |
| CMP-013 | uITRON syscall resolver and table | [`ghidra_scripts/ResolveUTronSyscallsScript.java`](../ghidra_scripts/ResolveUTronSyscallsScript.java) | FR60; table: data/fr60_utron_syscall_numbers |
| CMP-014 | Internal mask ROM loader script | [`ghidra_scripts/LoadInternalMaskRomScript.java`](../ghidra_scripts/LoadInternalMaskRomScript.java) | PlayStation |
| CMP-015 | Decode, coverage, emulator and binary tests | [`test/`](../test/) | FR60; partial FR81 |
| CMP-016 | Gradle build | [`build.gradle`](../build.gradle) | Local tag-only build and decode gates |
| CMP-017 | Upstream build workflow | [`.github/workflows/main.yml`](../.github/workflows/main.yml) | Four-version build matrix: 12.0, 12.0.4, 12.1.4, 12.2 |
| CMP-018 | Release workflow | [`.github/workflows/ghidra-rare-release.yml`](../.github/workflows/ghidra-rare-release.yml) | Generic |
| CMP-019 | Extension metadata | [`extension.properties`](../extension.properties) | Shared |
| CMP-020 | Help pages (skeleton) | [`src/main/help/`](../src/main/help/) | Template |

## Confirmation by architecture

"FR81" means checked against CM71-00105-1E. "FR60" means checked against the FR Family Instruction Manual CM71-00101-5E. That manual does not name FR60; FR81 manual 1.2 counts FR60 among the earlier FR Family. No FR60 hardware was tested.

| Defect | FR60 | FR60 evidence | FR81 |
|---|---|---|---|
| FR-DEF-007 ADDC | Confirmed | MB91460 appendix A; FR Family manual | Confirmed |
| FR-DEF-008 SUBC | Confirmed | MB91460 appendix A; FR Family manual | Confirmed |
| FR-DEF-009 STM1 | Rejected | See FR-DEF-009 | Rejected |
| FR-DEF-013 INT | Confirmed | MB91460 6.9.2, with 3.3 and 9.4.5 for vector contents | Confirmed |
| FR-DEF-014 JMP:D, CALL:D @Ri | Confirmed | MB91460 7.4.1 | Confirmed |
| FR-DEF-014 RET:D | Confirmed | MB91460 7.4.2 | Confirmed |
| FR-DEF-015 DIV0S | Confirmed | FR Family manual only | Confirmed |
| FR-DEF-016 DIV2 | Confirmed | FR Family manual only | Confirmed |
| FR-DEF-017 MUL/MULU | Confirmed | FR Family manual only | Confirmed |
| FR-DEF-018 ILM | Confirmed | MB91460 5.2 | Confirmed |
| FR-DEF-022 LD @R15+,R15 | Confirmed, verify on hardware | FR Family manual only | Confirmed, verify on hardware |

The MB91460 Series Hardware Manual (MN705-00001-3v0-E) names FR60. It does not give the D0/D1 and Z rules of step division, the multiplication flag rules or the R15 special case of `LD`; those rows rest on the FR Family manual. Its 6.9.2 words the INT destination as the vector address itself; 3.3 and the reset description (9.4.5) show that the vector is read from that address. No FR60 hardware was tested.

FR-DEF-001..006 and 019..021 concern FR81 only.

## Defects

| ID | Title | Severity | Architecture | Status |
|---|---|---|---|---|
| [FR-DEF-001](#fr-def-001) | FLDM register list is mapped to the wrong bits for FR0-FR4 | Critical | FR81 | `CONFIRMED` |
| [FR-DEF-002](#fr-def-002) | FSTM stores first and decrements SP afterwards | Critical | FR81 | `CONFIRMED` |
| [FR-DEF-003](#fr-def-003) | FLD/FST 16-bit word displacement fields overlap a fixed opcode bit | Critical | FR81 | `CONFIRMED` |
| [FR-DEF-004](#fr-def-004) | FsTOi produces a rounded float, not an integer | High | FR81 | `CONFIRMED` |
| [FR-DEF-005](#fr-def-005) | FiTOs and FsTOi are displayed as FMULs | Medium | FR81 | `CONFIRMED` |
| [FR-DEF-006](#fr-def-006) | LCALL:D sets RP 2 bytes past the return address | High | FR81 | `CONFIRMED` |
| [FR-DEF-007](#fr-def-007) | ADDC computes C and V from (Rj + C) | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-008](#fr-def-008) | SUBC passes (Rj - C) to the flag calculation | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-009](#fr-def-009) | STM1 with R15 (false positive) | High | FR60, FR81 | `REJECTED` |
| [FR-DEF-010](#fr-def-010) | FR81 language description says FR 60 | Low | FR81 | `CONFIRMED` |
| [FR-DEF-011](#fr-def-011) | Real-binary sample script relies on a missing build-toolchain.sh | Low | FR60 | `CONFIRMED` |
| [FR-DEF-012](#fr-def-012) | Main README barely mentions FR81 | Low | FR81 | `RESOLVED` |
| [FR-DEF-013](#fr-def-013) | INT calls the vector slot address and does not stack PS and PC | Critical | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-014](#fr-def-014) | JMP:D, CALL:D @Ri and RET:D use the value written by the delay slot | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-015](#fr-def-015) | DIV0S computes D1 with AND instead of XOR | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-016](#fr-def-016) | DIV2 overwrites Z with (MDH == 0) | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-017](#fr-def-017) | MUL overflow flag and MULU zero and overflow flags are wrong | Medium | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-018](#fr-def-018) | ILM is 4 bits instead of 5 and STILM omits its range rule | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-019](#fr-def-019) | FR81 decodes LDRES and STRES, which it does not have | Medium | FR81 | `CONFIRMED` |
| [FR-DEF-020](#fr-def-020) | FNEGs does not flip the sign of +0 | Low | FR81 | `CONFIRMED` |
| [FR-DEF-021](#fr-def-021) | Byte store with BP displacement is shown as STUB | Medium | FR81 | `CONFIRMED` |
| [FR-DEF-022](#fr-def-022) | LD @R15+,R15 adds 4 to the loaded value | Low | FR60, FR81 | `CONFIRMED` |

## Known limitations

| ID | Title | Severity | Architecture | Status |
|---|---|---|---|---|
| [FR-LIM-001](#fr-lim-001) | INTE has no P-code | Medium | FR60, FR81 | `CONFIRMED` |
| [FR-LIM-002](#fr-lim-002) | Several operations are opaque user operations | Low | FR60, FR81 | `ACCEPTED_LIMITATION` |
| [FR-LIM-003](#fr-lim-003) | ELF machine 84 auto-selects FR60 | Medium | FR81 | `CONFIRMED` |
| [FR-LIM-004](#fr-lim-004) | No comprehensive independent validation of FR81-specific instructions | High | FR81 | `CONFIRMED` |
| [FR-LIM-005](#fr-lim-005) | No documented validation on FR81S firmware | Medium | FR81S | `CONFIRMED` |
| [FR-LIM-006](#fr-lim-006) | Language IDs contain 16 although the CPU and address size are 32-bit | Low | FR60, FR81 | `ACCEPTED_LIMITATION` |
| [FR-LIM-007](#fr-lim-007) | The function analyzer is an unmodified template stub | Low | FR60 | `CONFIRMED` |
| [FR-LIM-008](#fr-lim-008) | R15 is not banked between SSP and USP by the S flag | Medium | FR60, FR81 | `CONFIRMED` |
| [FR-LIM-009](#fr-lim-009) | Loader is PlayStation DVRP specific and fixed to FR60 | Low | FR60 | `CONFIRMED` |

## Open questions

| ID | Title | Severity | Architecture | Status |
|---|---|---|---|---|
| [FR-AUD-001](#fr-aud-001) | INT may call the vector slot address instead of its contents | Critical | FR60, FR81 | `RESOLVED` |
| [FR-AUD-002](#fr-aud-002) | JMP:D, CALL:D and RET:D read the target after the delay slot | High | FR60, FR81 | `RESOLVED` |
| [FR-AUD-003](#fr-aud-003) | DIV0S formula for D1 | High | FR60, FR81 | `RESOLVED` |
| [FR-AUD-004](#fr-aud-004) | DIV2 overwrites Z at the end | Medium | FR60, FR81 | `RESOLVED` |
| [FR-AUD-005](#fr-aud-005) | MUL/MULU overflow flag formula | Medium | FR60, FR81 | `RESOLVED` |
| [FR-AUD-006](#fr-aud-006) | ILM is modelled as 4 bits | Medium | FR60, FR81 | `RESOLVED` |
| [FR-AUD-007](#fr-aud-007) | FPU completeness and semantics | Medium | FR81 | `OPEN` |
| [FR-AUD-008](#fr-aud-008) | Special register numbering, FCR/ESR/DBR layout | Medium | FR81 | `RESOLVED` |
| [FR-AUD-009](#fr-aud-009) | FR81 instruction set versus the manual | High | FR81 | `OPEN` |
| [FR-AUD-010](#fr-aud-010) | FR81 reuses the FR60 peripheral symbol map | Medium | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-011](#fr-aud-011) | Shared compiler spec; FPU argument passing undescribed | Medium | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-012](#fr-aud-012) | Shared DWARF mapping lacks FR81 registers | Low | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-013](#fr-aud-013) | LD @R15+,R15 result | Low | FR60, FR81 | `RESOLVED` |
| [FR-AUD-014](#fr-aud-014) | Exception, interrupt and MPU model | High | FR81 | `OPEN` |
| [FR-AUD-015](#fr-aud-015) | Release workflow uses a mutable external reference with write permission | Medium | Both | `RESOLVED` |
| [FR-AUD-016](#fr-aud-016) | DVRP opinion entry does not match the language definition | Low | FR60 | `NEEDS_INVESTIGATION` |
| [FR-AUD-017](#fr-aud-017) | DIV1 derives Z from MDH instead of the trial result | Medium | FR60, FR81 | `NEEDS_INVESTIGATION` |

## Details

### FR-DEF-001

**FLDM register list is mapped to the wrong bits for FR0-FR4**

- Category: FPU / decoding
- Status: `CONFIRMED`; severity: Critical; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 286-305
- Evidence: FR4..FR0 test fields fldm6..fldm1 instead of fldm4..fldm0. Reproduced: `07dc 0001` and `07dc 0002` load nothing; `07dc 0004` loads FR0; `07dc 0020` loads FR3 and FR5; `07dc 0040` loads FR4 and FR6. Manual 7.76, table 7.76-1: bits 0-15 are FR0-FR15.
- Impact: Wrong registers and wrong SP delta in the listing and decompiler.
- Next stage: FR-AUD-10 (encoding check in FR-AUD-04)

### FR-DEF-002

**FSTM stores first and decrements SP afterwards**

- Category: FPU / P-code
- Status: `CONFIRMED`; severity: Critical; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 314-379
- Evidence: Every entry is `*SP = FRn; SP = SP - 4`. `FST FRi,@-R15` (lines 238-241) pre-decrements and `FLDM` post-increments, so push and pop are asymmetric. Reproduced in P-code. Manual 7.89: `R15 - 4 → R15`, then store.
- Impact: Saved registers land 4 bytes above the correct slot; FSTM/FLDM pairs do not round-trip.
- Next stage: FR-AUD-10

### FR-DEF-003

**FLD/FST 16-bit word displacement fields overlap a fixed opcode bit**

- Category: FPU / operand decoding
- Status: `CONFIRMED`; severity: Critical; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc), [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 210-230; 75-77
- Evidence: The signed 3-bit fields `o14shi`/`o14uhi` = bits (0,2), but `op14` already fixes bit 2. Reproduced: R15 form with zero displacement `07d4 0000` decodes as `@(SP,-0x10000)`; R14 form with all ones `07d3 fff0` decodes as `+0xfffc`, never negative. Manual 7.72, 7.73: `o14` is signed for R14, `u14` unsigned for R15, with only two bits in the first halfword.
- Impact: Wrong stack offsets for R15 forms; negative R14 offsets cannot be expressed.
- Next stage: FR-AUD-04, FR-AUD-10

### FR-DEF-004

**FsTOi produces a rounded float, not an integer**

- Category: FPU / P-code
- Status: `CONFIRMED`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 180-182
- Evidence: Uses P-code `round()`, whose result is floating point; float-to-integer conversion is `trunc()`. The source comment states rounding is unverified. Manual 7.90: `(int) FRj → FRi`.
- Impact: Integer result has a float bit pattern; data types propagate wrongly. The required rounding mode still needs the manual (FR-AUD-007).
- Next stage: FR-AUD-07, FR-AUD-10

### FR-DEF-005

**FiTOs and FsTOi are displayed as FMULs**

- Category: FPU / display
- Status: `CONFIRMED`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 175, 180
- Evidence: Both constructors are declared `:FMULs`. Reproduced: `07a8 0010` and `07a9 0010` print `FMULs FR1, FR0`. Manual 7.69, 7.90.
- Impact: Misleading disassembly.
- Next stage: FR-AUD-10

### FR-DEF-006

**LCALL:D sets RP 2 bytes past the return address**

- Category: Control flow
- Status: `CONFIRMED`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 61-66
- Evidence: `RP = inst_next + 2`, but in a delay-slot constructor `inst_next` already includes the slot, as `CALL:D` relies on. Reproduced at 0x1000: RP = 0x1008, expected 0x1006. Manual 7.97: `PC + 6 → RP`.
- Impact: Wrong return address value in emulation and data flow.
- Next stage: FR-AUD-10

### FR-DEF-007

**ADDC computes C and V from (Rj + C)**

- Category: Flags / P-code
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 380-384
- Evidence: The two-operand `carry`/`scarry` receive `rj + C`, which wraps. Example: Rj=0xFFFFFFFF, C=1 gives an operand of 0 and C=0, while the 33-bit sum carries. V is wrong for Rj=0x7FFFFFFF, C=1. Manual 7.4: flags follow `Ri + Rj + C`. Emulation: C and V wrong in 10 of 800 cases each; results correct.
- Impact: Wrong flags in multi-word arithmetic.
- Next stage: FR-AUD-05, FR-AUD-10

### FR-DEF-008

**SUBC passes (Rj - C) to the flag calculation**

- Category: Flags / P-code
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 416-420
- Evidence: The result is `Ri - Rj - C`, but flags are computed for `Ri - (Rj - C)`. Reproduced in P-code. Manual 7.169: flags follow `Ri - Rj - C`. Emulation: C wrong in 23, V in 18 of 800 cases; results correct.
- Impact: Wrong C and V whenever the incoming carry is 1.
- Next stage: FR-AUD-05, FR-AUD-10

### FR-DEF-009

**STM1 with R15 (false positive)**

- Category: Stack / P-code
- Status: `REJECTED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 202-207
- Evidence: **This finding was wrong.** `*[ram]:4 SP = SP + 4` stores the value `SP + 4`; it does not assign to SP. Emulated P-code: `8f01` moves SP 0x8000 to 0x7ffc; `8f03` moves it to 0x7ff8 with the original R15 at 0x7ffc. This matches both manuals. The earlier text "Reproduced: 8f01 leaves SP unchanged" was not true.
- Impact: None.
- Next stage: None

### FR-DEF-010

**FR81 language description says FR 60**

- Category: Language definition
- Status: `CONFIRMED`; severity: Low; architecture: FR81
- Source: [`data/languages/fr60.ldefs`](../data/languages/fr60.ldefs); lines: 28
- Evidence: The FR81 entry reads `Fujitsu FR 60 Instruction Set`.
- Impact: Users may pick the wrong language in the import dialog.
- Next stage: FR-AUD-10

### FR-DEF-011

**Real-binary sample script relies on a missing build-toolchain.sh**

- Category: Test infrastructure
- Status: `CONFIRMED`; severity: Low; architecture: FR60
- Source: [`test/fetch-real-samples.sh`](../test/fetch-real-samples.sh); lines: 3
- Evidence: The referenced script is not tracked in the repository.
- Impact: The public-source binary results cannot be reproduced from the repository alone.
- Next stage: FR-AUD-01

### FR-DEF-012

**Main README barely mentions FR81**

- Category: Documentation
- Status: `RESOLVED`; severity: Low; architecture: FR81
- Source: [`readme.md`](../readme.md); lines: baseline 1-12
- Evidence: At the baseline the README described FR60; FR81 appeared only in the fork note.
- Impact: Addressed by the FR-AUD-00 documentation change.
- Next stage: FR-AUD-00

### FR-LIM-001

**INTE has no P-code**

- Category: Instruction semantics
- Status: `CONFIRMED`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 1048
- Evidence: `INTE ... unimpl`, comment says emulator only. Reproduced: translation fails. Manual 7.93 defines the operation (stack PS and PC, ILM=4, clear S, vector at TBR+0x3D8), so it can be implemented.
- Impact: Emulation stops and the decompiler warns.
- Next stage: FR-AUD-07

### FR-LIM-002

**Several operations are opaque user operations**

- Category: P-code
- Status: `ACCEPTED_LIMITATION`; severity: Low; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 157-166
- Evidence: Coprocessor (FR60 only, excluded for FR81), LDRES/STRES, INT prelude and `clz`. Behaviour of external hardware cannot be fully modelled; `clz` could be re-evaluated against P-code `lzcount`. Manual 1.2 removes LDRES/STRES from FR81 (FR-DEF-019).
- Impact: No data flow through these operations.
- Next stage: FR-AUD-05

### FR-LIM-003

**ELF machine 84 auto-selects FR60**

- Category: Import
- Status: `CONFIRMED`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr60.opinion`](../data/languages/fr60.opinion); lines: 2-4
- Evidence: Only the FR60 processor is listed for primary 84.
- Impact: FR81 must be chosen manually.
- Next stage: FR-AUD-09

### FR-LIM-004

**No comprehensive independent validation of FR81-specific instructions**

- Category: Validation
- Status: `CONFIRMED`; severity: High; architecture: FR81
- Source: [`test/emu_tests.py`](../test/emu_tests.py), [`GHIDRA-RARE.md`](../GHIDRA-RARE.md); lines: 9-19; Limits
- Evidence: Upstream emulator cases use only shared-core instructions and the decode oracle is GNU fr30. FR-AUD-00 checked selected FR81 encodings against the FR81 manual with `pypcode`; there is no systematic per-instruction validation, none in Ghidra itself and none on hardware.
- Impact: FR81 errors pass the test suite (see FR-DEF-001..006).
- Next stage: FR-AUD-09

### FR-LIM-005

**No documented validation on FR81S firmware**

- Category: Validation
- Status: `CONFIRMED`; severity: Medium; architecture: FR81S
- Source: [`GHIDRA-RARE.md`](../GHIDRA-RARE.md); lines: Limits
- Evidence: No test, sample or report in the repository covers FR81S firmware.
- Impact: FR81S support is unverified.
- Next stage: FR-AUD-11, FR-AUD-12

### FR-LIM-006

**Language IDs contain 16 although the CPU and address size are 32-bit**

- Category: Language ID
- Status: `ACCEPTED_LIMITATION`; severity: Low; architecture: FR60, FR81
- Source: [`data/languages/fr60.ldefs`](../data/languages/fr60.ldefs); lines: 13, 27
- Evidence: `fr60:BE:16:default` and `fr81:BE:16:default` with `size="32"`. IDs are stored in existing Ghidra projects and must not change.
- Impact: Cosmetic.
- Next stage: None

### FR-LIM-007

**The function analyzer is an unmodified template stub**

- Category: Java
- Status: `CONFIRMED`; severity: Low; architecture: FR60
- Source: [`src/main/java/fr60/fr60Analyzer.java`](../src/main/java/fr60/fr60Analyzer.java); lines: 30-74
- Evidence: `canAnalyze` returns false; name is `My Analyzer`. The README claim about automatic call identification is not implemented by this class.
- Impact: No analyzer behaviour.
- Next stage: FR-AUD-08

### FR-LIM-008

**R15 is not banked between SSP and USP by the S flag**

- Category: Register model
- Status: `CONFIRMED`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.slaspec`](../data/languages/fr60.slaspec), [`data/languages/fr81.slaspec`](../data/languages/fr81.slaspec); lines: 8-11; 8-11
- Evidence: SP, SSP and USP are independent registers; no constructor switches them.
- Impact: Stack data flow across mode changes is not modelled.
- Next stage: FR-AUD-06

### FR-LIM-009

**Loader is PlayStation DVRP specific and fixed to FR60**

- Category: Firmware loader
- Status: `CONFIRMED`; severity: Low; architecture: FR60
- Source: [`src/main/java/fr60/DVRPFirmwareLoader.java`](../src/main/java/fr60/DVRPFirmwareLoader.java); lines: 51-52, 298-327
- Evidence: Hard-coded language and memory map; no free test image.
- Impact: Not usable for other hardware; untested.
- Next stage: FR-AUD-09

### FR-AUD-001

**INT may call the vector slot address instead of its contents**

- Category: Exceptions / P-code
- Status: `RESOLVED`; severity: Critical; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 1040-1045
- Evidence: Reproduced P-code is `call [TBR+0x3FC-4*u8]`, an indirect call to the computed address with no load. The source comment uses parentheses elsewhere for memory contents. PS/PC stacking is hidden in a user op. **Answered by the manual; tracked as FR-DEF-013.**
- Impact: Wrong call graph for software interrupts if the slot holds a pointer.
- Next stage: See FR-DEF-013

### FR-AUD-002

**JMP:D, CALL:D and RET:D read the target after the delay slot**

- Category: Delay slots
- Status: `RESOLVED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 997-1037
- Evidence: Reproduced: `JMP:D @R1` with `LDI:8 #0,R1` in the slot jumps to the new R1. Hardware behaviour must be taken from the manual. **Answered by the manual; tracked as FR-DEF-014.**
- Impact: Possible wrong targets.
- Next stage: See FR-DEF-014

### FR-AUD-003

**DIV0S formula for D1**

- Category: Division
- Status: `RESOLVED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 623-629
- Evidence: `D1 = D0 && (Ri < 0)` yields 0 for a non-negative dividend with a negative divisor; a sign XOR would be expected. **Answered by the manual; tracked as FR-DEF-015.**
- Impact: Signed division may emulate wrongly.
- Next stage: See FR-DEF-015

### FR-AUD-004

**DIV2 overwrites Z at the end**

- Category: Division
- Status: `RESOLVED`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 661-675
- Evidence: `Z = (MDH == 0)` replaces the Z from the trial add/subtract, which DIV3 consumes. **Answered by the manual; tracked as FR-DEF-016.**
- Impact: Possible wrong quotient correction.
- Next stage: See FR-DEF-016

### FR-AUD-005

**MUL/MULU overflow flag formula**

- Category: Flags
- Status: `RESOLVED`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 113-117
- Evidence: V tests overflow of a 64-bit product (`0xFFFF... / val2`) with 32-bit operands. **Answered by the manual; tracked as FR-DEF-017.**
- Impact: Possible wrong V.
- Next stage: See FR-DEF-017

### FR-AUD-006

**ILM is modelled as 4 bits**

- Category: Processor status
- Status: `RESOLVED`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 143, 148, 1273-1274
- Evidence: `PS[16,4]` and `u8 & 0x0f`; field width must be checked for both CPUs. **Answered by the manual; tracked as FR-DEF-018.**
- Impact: Interrupt level may be truncated.
- Next stage: See FR-DEF-018

### FR-AUD-007

**FPU completeness and semantics**

- Category: FPU
- Status: `OPEN`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 141-207
- Evidence: Manual 7.67, 7.79, 7.91 and 3.3.14 agree with the code on FSUBs, FMSUBs, FCMPs operand order and FCC bits 31-28; only round-to-nearest can be set. FNEGs is FR-DEF-020. FPU exceptions, special values and int conversion rounding remain unchecked. The FCR text (3.3.14) and FCMPs page name the compared operands differently.
- Impact: Possible wrong FPU results.
- Next stage: FR-AUD-07

### FR-AUD-008

**Special register numbering, FCR/ESR/DBR layout**

- Category: Registers
- Status: `RESOLVED`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc), [`data/languages/fr81.slaspec`](../data/languages/fr81.slaspec); lines: 88-92; 8
- Evidence: Manual tables 6.2-2 and 6.2-3 match the register numbering; FCC position matches 3.3.14. PS ILM is FR-DEF-018. ESR contents are not modelled or checked.
- Impact: Wrong register names possible.
- Next stage: FR-AUD-06

### FR-AUD-009

**FR81 instruction set versus the manual**

- Category: ISA completeness
- Status: `OPEN`; severity: High; architecture: FR81
- Source: [`data/languages/fr81.slaspec`](../data/languages/fr81.slaspec), [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 21-24
- Evidence: Mnemonic-level comparison with Appendix A.2 found a constructor for each instruction (branch conditions come from subtables). Extra: LDRES, STRES (FR-DEF-019) and STUB (FR-DEF-021). Encodings and operands were not compared one by one.
- Impact: Missing or extra instructions possible.
- Next stage: FR-AUD-03

### FR-AUD-010

**FR81 reuses the FR60 peripheral symbol map**

- Category: Processor spec
- Status: `NEEDS_INVESTIGATION`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr60.pspec`](../data/languages/fr60.pspec); lines: 1-574
- Evidence: 495 symbol entries; applicability to FR81S devices is not established. Sharing a pspec is not by itself a defect.
- Impact: Possibly misleading I/O labels on FR81S.
- Next stage: FR-AUD-11

### FR-AUD-011

**Shared compiler spec; FPU argument passing undescribed**

- Category: ABI
- Status: `NEEDS_INVESTIGATION`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr60.cspec`](../data/languages/fr60.cspec); lines: 30-74
- Evidence: Parameters are R4-R7 and stack; no FR registers. Needs compiler ABI evidence.
- Impact: Float parameters may be recovered wrongly.
- Next stage: FR-AUD-08

### FR-AUD-012

**Shared DWARF mapping lacks FR81 registers**

- Category: DWARF
- Status: `NEEDS_INVESTIGATION`; severity: Low; architecture: FR81
- Source: [`data/languages/fr60.dwarf`](../data/languages/fr60.dwarf); lines: 1-18
- Evidence: No BP, FCR, ESR, DBR or FR0-FR15 entries. Official DWARF numbering unknown.
- Impact: Debug variables in FPU registers not mapped.
- Next stage: FR-AUD-08

### FR-AUD-013

**LD @R15+,R15 result**

- Category: Loads
- Status: `RESOLVED`; severity: Low; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 833-836
- Evidence: Reproduced: loaded value plus 4. **Answered by the manual; tracked as FR-DEF-022.**
- Impact: Edge case.
- Next stage: See FR-DEF-022

### FR-AUD-014

**Exception, interrupt and MPU model**

- Category: Exceptions and MPU
- Status: `OPEN`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 1-435
- Evidence: No exception-entry or MPU modelling; RETI pops through SP. Manual 7.145: RETI uses SSP, applies the ILM range rule, and is privileged; privilege mode is not modelled.
- Impact: Limited analysis of handlers.
- Next stage: FR-AUD-07

### FR-AUD-015

**Release workflow uses a mutable external reference with write permission**

- Category: CI supply chain
- Status: `RESOLVED`; severity: Medium; architecture: Both
- Source: [`.github/workflows/ghidra-rare-release.yml`](../.github/workflows/ghidra-rare-release.yml); lines: 8-38
- Evidence: `aleph-void/Ghidra-Rare/.../module-release.yml@main` with `contents: write`; its tools are checked out unpinned. A weekly schedule with `check_new` can publish a release if scheduled workflows are enabled in the fork.
- Impact: Unreviewed external changes run in the fork; unexpected releases possible.
- Resolution: 1c3fd5f replaced the external scheduled workflow with a local tag-only workflow; edfa01d added the mandatory decode gate. Only publication has write permission. Tagged execution remains unverified; third-party action SHA pinning is a separate hardening opportunity.

### FR-AUD-016

**DVRP opinion entry does not match the language definition**

- Category: Importer opinion
- Status: `NEEDS_INVESTIGATION`; severity: Low; architecture: FR60
- Source: [`data/languages/fr60.opinion`](../data/languages/fr60.opinion); lines: 15-17
- Evidence: `processor="fr60" size="16"` versus `FR60`, size 32. The loader hard-codes its own load spec.
- Impact: Entry may be dead.
- Next stage: FR-AUD-09

### FR-DEF-013

**INT calls the vector slot address and does not stack PS and PC**

- Category: Exceptions / P-code
- Status: `CONFIRMED`; severity: Critical; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 1040-1045
- Evidence: Manual 7.92: push PS and PC+2 to SSP, clear I and S, load PC from the contents of TBR+0x3FC-4*u8. The P-code calls the computed address itself and hides the rest in a user op.
- Impact: Wrong call graph and stack model for software interrupts.
- Next stage: FR-AUD-10

### FR-DEF-014

**JMP:D, CALL:D @Ri and RET:D use the value written by the delay slot**

- Category: Delay slots
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 997-1037
- Evidence: Manual 6.5.2: a delay slot that updates Ri or RP does not affect the branch destination. Reproduced for `JMP:D @R1`. FR Family manual 7.95 and 7.97 examples show JMP:D and CALL:D using the old Ri. MB91460 7.4.1 and 7.4.2 state that updating Ri or RP in the slot does not affect the target, which covers JMP:D, CALL:D @Ri and RET:D on FR60.
- Impact: Wrong branch and return targets.
- Next stage: FR-AUD-10

### FR-DEF-015

**DIV0S computes D1 with AND instead of XOR**

- Category: Division
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 623-629
- Evidence: Manual 7.34: `D1 = MDL[31] ^ Ri[31]`. The code gives 0 for a non-negative dividend and negative divisor. Emulation of the full DIV0S..DIV4S sequence: 326 of 589 signed cases wrong; with only D1 fixed in a temporary copy, 83 remain.
- Impact: Wrong signed quotient in emulation.
- Next stage: FR-AUD-10

### FR-DEF-016

**DIV2 overwrites Z with (MDH == 0)**

- Category: Division
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 661-675
- Evidence: Manual 7.37: Z reports the trial result. DIV3 (7.38) then adds 1 to MDL when Z is set. With only Z fixed, 275 signed cases remain wrong; with both DIV fixes, none. Unsigned division: none wrong. The fixes were not applied to the repository.
- Impact: Possible wrong quotient correction.
- Next stage: FR-AUD-10

### FR-DEF-017

**MUL overflow flag and MULU zero and overflow flags are wrong**

- Category: Flags
- Status: `CONFIRMED`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 113-117, 593-606
- Evidence: Manual 7.133, 7.135. MUL tests V with an unsigned formula: 2 * -1 gives V=1 although -2 fits. MULU sets Z from the 64-bit result instead of MDL. MULU V matches the manual. Emulation: MUL V wrong in 31, MULU Z in 5, MULU V in 9 of 400 cases. The 9 are Ri = 0, where the formula divides by zero (the test interpreter returns 0 for that; other engines may raise). An earlier statement that MULU V matched was wrong.
- Impact: Wrong flags after multiplication.
- Next stage: FR-AUD-10

### FR-DEF-018

**ILM is 4 bits instead of 5 and STILM omits its range rule**

- Category: Processor status
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 143, 148, 1273-1275
- Evidence: Manual 3.3: ILM is PS bits 20-16, initial value 01111B. Manual 7.165: 5-bit operand; when ILM >= 16, values below 16 get 16 added. The FR Family manual agrees (3.3.2, 7.123).
- Impact: Interrupt level is truncated.
- Next stage: FR-AUD-10

### FR-DEF-019

**FR81 decodes LDRES and STRES, which it does not have**

- Category: ISA / decoding
- Status: `CONFIRMED`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 157-160 and their constructors
- Evidence: Manual 1.2: these raise an undefined instruction exception on FR81. Reproduced: `bc00` and `bd00` decode.
- Impact: Data can be disassembled as valid code.
- Next stage: FR-AUD-10

### FR-DEF-020

**FNEGs does not flip the sign of +0**

- Category: FPU / P-code
- Status: `CONFIRMED`; severity: Low; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 205-207
- Evidence: Manual 7.81: `FRj × -1`. `0 f- (+0)` is +0.
- Impact: Wrong signed zero.
- Next stage: FR-AUD-10

### FR-DEF-021

**Byte store with BP displacement is shown as STUB**

- Category: Display
- Status: `CONFIRMED`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 106-109
- Evidence: The manual instruction is `STB @(BP, udisp16)`; no STUB instruction appears in its text.
- Impact: Misleading disassembly.
- Next stage: FR-AUD-10

### FR-DEF-022

**LD @R15+,R15 adds 4 to the loaded value**

- Category: Loads
- Status: `CONFIRMED`; severity: Low; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 833-836
- Evidence: Manual 7.102: when Ri is R15, the value read from memory ends up in R15. The wording is awkward; confirm on hardware. Both manuals share the awkward wording; this is the weakest of the confirmed findings.
- Impact: Wrong SP after this form.
- Next stage: FR-AUD-10

### FR-AUD-017

**DIV1 derives Z from MDH instead of the trial result**

- Category: Division
- Status: `NEEDS_INVESTIGATION`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 639-658
- Evidence: Manual 7.36 says Z reports the step result; confirm the case where the trial value is not written back.
- Impact: Possible wrong Z.
- Next stage: FR-AUD-05

## Preliminary hypotheses

| Hypothesis | Verdict |
|---|---|
| FR81 has an FR60 description | Confirmed: FR-DEF-010 |
| README under-reports FR81 | Confirmed, resolved: FR-DEF-012 |
| Shared processor specification | True as a fact; applicability open: FR-AUD-010 |
| Shared compiler specification | True as a fact; not classified as a defect: FR-AUD-011 |
| Shared DWARF mapping | True as a fact: FR-AUD-012 |
| Language IDs contain 16 | Confirmed: FR-LIM-006 |
| INTE uses unimpl | Confirmed: FR-LIM-001 |
| Coprocessor user operations | Confirmed, expected: FR-LIM-002 (FR60 only) |
| ELF import prefers FR60 | Confirmed: FR-LIM-003 |
| No independent FR81 validation | Confirmed: FR-LIM-004 |
| No FR81S firmware validation | Confirmed for this repository: FR-LIM-005 |
| FPU completeness needs audit | Justified: FR-DEF-001..005, FR-DEF-020, FR-AUD-007 |
| Exception and interrupt semantics need audit | Justified: FR-DEF-013, FR-AUD-014 |

## Reproducing the encodings

Compile outside the working tree, then load the `.sla` with `pypcode`:

```sh
cp -r data/languages /tmp/sl && cd /tmp/sl
BIN=$(python3 -c 'import pypcode,os;print(os.path.dirname(pypcode.__file__))')/bin
"$BIN/sleigh" fr60.slaspec fr60.sla
"$BIN/sleigh" fr81.slaspec fr81.sla
python3 - <<'EOF'
import pypcode, xml.etree.ElementTree as ET
ld = [l for l in ET.parse('fr60.ldefs').getroot().findall('language') if l.get('processor') == 'FR81'][0]
ctx = pypcode.Context(pypcode.ArchLanguage('.', ld))
for h in ('07dc0004', '07dc0020', '17dc8000', '07d40000', '8f01', 'ad10'):
    b = bytes.fromhex(h)
    for i in ctx.disassemble(b, 0x1000, max_instructions=1).instructions:
        print(h, i.mnem, i.body)
    for op in ctx.translate(b, 0x1000, max_instructions=1).ops:
        print('   ', pypcode.PcodePrettyPrinter.fmt_op(op))
EOF
```

## FR-AUD-01.4 reproduction follow-up

Full-tree constructor coverage reproduced numerically (FR81 401/408 with additional FLDM corpus; FR60 251/258). See VALIDATION.md. The six unobserved immediate constructors have opcode prefixes op7 52, 50, 54, 5A, 58, 5C (hex), each partitioned by the corresponding op8 pair A4/A5, A0/A1, A8/A9, B4/B5, B0/B1, B8/B9. CC RA (cc=0) overlaps explicit BRA and BRA:D. This establishes opcode-prefix overlap, not a formal proof of compiler selection for every context. No defect status is changed; FR-DEF-001 remains confirmed. GNU FR30 is not an independent FR81 oracle.

## Emulator reproduction disposition

FR-AUD-01.5 reproduced nine shared-core cases on each language in Ghidra 12.2. Expectation and semantic-only ADD mutations were rejected, and original SLA restoration was verified. See VALIDATION.md for CI evidence. This does not resolve any outstanding semantic defect or establish comprehensive FR81-specific validation. FR-AUD-01.6 begins with the upstream FR30 ELF sample pipeline; automatic ELF language selection remains FR60.

## FR-AUD-01.6R — Version-dependent compatibility findings

Evidence: real binary matrix run 51826162627; four extracted artifacts independently compared locally. Identical sample manifests and all 24 executable images verified. Ghidra 12.1.4 is the comparison baseline, not an architectural oracle. Lightweight run 51839564965 passed 15 tests including multiline failure parsing.

| ID | Status | Observation | Next investigation |
|---|---|---|---|
| FR-COMPAT-001 | REPRODUCED | 12.0 and 12.0.4 each fail 10 Lua functions with Overlapping input varnodes; 12.1.4 has no failures | ABI, register pairs, DWARF and decompiler isolation |
| FR-COMPAT-002 | REPRODUCED | Instruction overlap messages occur in all four versions: 376, 376, 378, 383 respectively; 12.2 has 185 Bad instruction count exceeded failures | Delay-slot control flow and minimal reproducer; causality not established |
| FR-COMPAT-003 | REPRODUCED | 12.2 removes 205 instruction addresses and adds 15 relative to 12.1.4; no common-address byte/text differences. Older versions match the reference listing | Identify changed code regions and analysis decisions |

These are compatibility observations, not confirmed SLEIGH defects. In particular overlap messages are not unique to 12.2 and can occur in successful decompilation. No relationship to FR-DEF-014 is established. The local comparison reproduced the algorithm independently; execution of the exact repository script in the differential CI job remains pending. Strict real-binary gates remain unchanged.
