# Audit register

Stage FR-AUD-00. Baseline commit `cc91ae7f3085f2e64f9ce07a1038fd4b8ed5d477`. Line numbers refer to that commit.

Evidence comes from reading the source and, where marked "Reproduced", from compiling both `.slaspec` files with the Sleigh compiler bundled in `pypcode` 4.1.0 and translating individual encodings. This is not Ghidra itself and is not a hardware oracle. The Fujitsu programming manual was **not** accessed; anything that depends on it is not marked `CONFIRMED`.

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
| CMP-016 | Gradle build | [`build.gradle`](../build.gradle) | Generic |
| CMP-017 | Upstream build workflow | [`.github/workflows/main.yml`](../.github/workflows/main.yml) | Generic; Ghidra 12.0, 12.0.4 |
| CMP-018 | Release workflow | [`.github/workflows/ghidra-rare-release.yml`](../.github/workflows/ghidra-rare-release.yml) | Generic |
| CMP-019 | Extension metadata | [`extension.properties`](../extension.properties) | Shared |
| CMP-020 | Help pages (skeleton) | [`src/main/help/`](../src/main/help/) | Template |

## Confirmed and resolved defects

| ID | Title | Severity | Architecture | Status |
|---|---|---|---|---|
| [FR-DEF-001](#fr-def-001) | FLDM register list is mapped to the wrong bits for FR0-FR4 | Critical | FR81 | `CONFIRMED` |
| [FR-DEF-002](#fr-def-002) | FSTM stores first and decrements SP afterwards | Critical | FR81 | `CONFIRMED` |
| [FR-DEF-003](#fr-def-003) | FLD/FST 16-bit word displacement fields overlap a fixed opcode bit | Critical | FR81 | `CONFIRMED` |
| [FR-DEF-004](#fr-def-004) | FsTOi produces a rounded float, not an integer | High | FR81 | `CONFIRMED` |
| [FR-DEF-005](#fr-def-005) | FiTOs and FsTOi are displayed as FMULs | High | FR81 | `CONFIRMED` |
| [FR-DEF-006](#fr-def-006) | LCALL:D sets RP 2 bytes past the return address | High | FR81 | `CONFIRMED` |
| [FR-DEF-007](#fr-def-007) | ADDC computes C and V from (Rj + C) | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-008](#fr-def-008) | SUBC passes (Rj - C) to the flag calculation | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-009](#fr-def-009) | STM1 does not allocate a stack slot for R15 | High | FR60, FR81 | `CONFIRMED` |
| [FR-DEF-010](#fr-def-010) | FR81 language description says FR 60 | Low | FR81 | `CONFIRMED` |
| [FR-DEF-011](#fr-def-011) | Real-binary sample script relies on a missing build-toolchain.sh | Low | FR60 | `CONFIRMED` |
| [FR-DEF-012](#fr-def-012) | Main README barely mentions FR81 | Low | FR81 | `RESOLVED` |

## Known limitations

| ID | Title | Severity | Architecture | Status |
|---|---|---|---|---|
| [FR-LIM-001](#fr-lim-001) | INTE has no P-code | Medium | FR60, FR81 | `CONFIRMED` |
| [FR-LIM-002](#fr-lim-002) | Several operations are opaque user operations | Low | FR60, FR81 | `ACCEPTED_LIMITATION` |
| [FR-LIM-003](#fr-lim-003) | ELF machine 84 auto-selects FR60 | Medium | FR81 | `CONFIRMED` |
| [FR-LIM-004](#fr-lim-004) | No independent validation of FR81-specific instructions | High | FR81 | `CONFIRMED` |
| [FR-LIM-005](#fr-lim-005) | No documented validation on FR81S firmware | Medium | FR81S | `CONFIRMED` |
| [FR-LIM-006](#fr-lim-006) | Language IDs contain 16 although the CPU and address size are 32-bit | Low | FR60, FR81 | `ACCEPTED_LIMITATION` |
| [FR-LIM-007](#fr-lim-007) | The function analyzer is an unmodified template stub | Low | FR60 | `CONFIRMED` |
| [FR-LIM-008](#fr-lim-008) | R15 is not banked between SSP and USP by the S flag | Medium | FR60, FR81 | `CONFIRMED` |
| [FR-LIM-009](#fr-lim-009) | Loader is PlayStation DVRP specific and fixed to FR60 | Low | FR60 | `CONFIRMED` |

## Open questions

| ID | Title | Severity | Architecture | Status |
|---|---|---|---|---|
| [FR-AUD-001](#fr-aud-001) | INT may call the vector slot address instead of its contents | Critical | FR60, FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-002](#fr-aud-002) | JMP:D, CALL:D and RET:D read the target after the delay slot | High | FR60, FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-003](#fr-aud-003) | DIV0S formula for D1 | High | FR60, FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-004](#fr-aud-004) | DIV2 overwrites Z at the end | Medium | FR60, FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-005](#fr-aud-005) | MUL/MULU overflow flag formula | Medium | FR60, FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-006](#fr-aud-006) | ILM is modelled as 4 bits | Medium | FR60, FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-007](#fr-aud-007) | FPU completeness and semantics | High | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-008](#fr-aud-008) | Special register numbering, FCR/ESR/DBR layout | Medium | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-009](#fr-aud-009) | FR81 instruction set versus the manual | High | FR81 | `OPEN` |
| [FR-AUD-010](#fr-aud-010) | FR81 reuses the FR60 peripheral symbol map | Medium | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-011](#fr-aud-011) | Shared compiler spec; FPU argument passing undescribed | Medium | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-012](#fr-aud-012) | Shared DWARF mapping lacks FR81 registers | Low | FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-013](#fr-aud-013) | LD @R15+,R15 result | Low | FR60, FR81 | `NEEDS_INVESTIGATION` |
| [FR-AUD-014](#fr-aud-014) | Exception, interrupt and MPU model | High | FR81 | `OPEN` |
| [FR-AUD-015](#fr-aud-015) | Release workflow uses a mutable external reference with write permission | Medium | Both | `OPEN` |
| [FR-AUD-016](#fr-aud-016) | DVRP opinion entry does not match the language definition | Low | FR60 | `NEEDS_INVESTIGATION` |

## Details

### FR-DEF-001

**FLDM register list is mapped to the wrong bits for FR0-FR4**

- Category: FPU / decoding
- Status: `CONFIRMED`; severity: Critical; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 286-305
- Evidence: FR4..FR0 test fields fldm6..fldm1 instead of fldm4..fldm0. Reproduced: `07dc 0001` and `07dc 0002` load nothing; `07dc 0004` loads FR0; `07dc 0020` loads FR3 and FR5; `07dc 0040` loads FR4 and FR6.
- Impact: Wrong registers and wrong SP delta in the listing and decompiler.
- Next stage: FR-AUD-10 (encoding check in FR-AUD-04)

### FR-DEF-002

**FSTM stores first and decrements SP afterwards**

- Category: FPU / P-code
- Status: `CONFIRMED`; severity: Critical; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 314-379
- Evidence: Every entry is `*SP = FRn; SP = SP - 4`. `FST FRi,@-R15` (lines 238-241) pre-decrements and `FLDM` post-increments, so push and pop are asymmetric. Reproduced in P-code.
- Impact: Saved registers land 4 bytes above the correct slot; FSTM/FLDM pairs do not round-trip.
- Next stage: FR-AUD-10

### FR-DEF-003

**FLD/FST 16-bit word displacement fields overlap a fixed opcode bit**

- Category: FPU / operand decoding
- Status: `CONFIRMED`; severity: Critical; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc), [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 210-230; 75-77
- Evidence: The signed 3-bit fields `o14shi`/`o14uhi` = bits (0,2), but `op14` already fixes bit 2. Reproduced: R15 form with zero displacement `07d4 0000` decodes as `@(SP,-0x10000)`; R14 form with all ones `07d3 fff0` decodes as `+0xfffc`, never negative.
- Impact: Wrong stack offsets for R15 forms; negative R14 offsets cannot be expressed.
- Next stage: FR-AUD-04, FR-AUD-10

### FR-DEF-004

**FsTOi produces a rounded float, not an integer**

- Category: FPU / P-code
- Status: `CONFIRMED`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 180-182
- Evidence: Uses P-code `round()`, whose result is floating point; float-to-integer conversion is `trunc()`. The source comment states rounding is unverified.
- Impact: Integer result has a float bit pattern; data types propagate wrongly. The required rounding mode still needs the manual (FR-AUD-007).
- Next stage: FR-AUD-07, FR-AUD-10

### FR-DEF-005

**FiTOs and FsTOi are displayed as FMULs**

- Category: FPU / display
- Status: `CONFIRMED`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 175, 180
- Evidence: Both constructors are declared `:FMULs`. Reproduced: `07a8 0010` and `07a9 0010` print `FMULs FR1, FR0`.
- Impact: Misleading disassembly.
- Next stage: FR-AUD-10

### FR-DEF-006

**LCALL:D sets RP 2 bytes past the return address**

- Category: Control flow
- Status: `CONFIRMED`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 61-66
- Evidence: `RP = inst_next + 2`, but in a delay-slot constructor `inst_next` already includes the slot, as `CALL:D` relies on. Reproduced at 0x1000: RP = 0x1008, expected 0x1006.
- Impact: Wrong return address value in emulation and data flow.
- Next stage: FR-AUD-10

### FR-DEF-007

**ADDC computes C and V from (Rj + C)**

- Category: Flags / P-code
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 380-384
- Evidence: The two-operand `carry`/`scarry` receive `rj + C`, which wraps. Example: Rj=0xFFFFFFFF, C=1 gives an operand of 0 and C=0, while the 33-bit sum carries. V is wrong for Rj=0x7FFFFFFF, C=1.
- Impact: Wrong flags in multi-word arithmetic.
- Next stage: FR-AUD-05, FR-AUD-10

### FR-DEF-008

**SUBC passes (Rj - C) to the flag calculation**

- Category: Flags / P-code
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 416-420
- Evidence: The result is `Ri - Rj - C`, but flags are computed for `Ri - (Rj - C)`. Reproduced in P-code.
- Impact: Wrong C and V whenever the incoming carry is 1.
- Next stage: FR-AUD-05, FR-AUD-10

### FR-DEF-009

**STM1 does not allocate a stack slot for R15**

- Category: Stack / P-code
- Status: `CONFIRMED`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 202-207
- Evidence: The R15 entry does `SP -= 4; store; SP += 4`. Reproduced: `8f01` leaves SP unchanged; in `8f03` (R14, R15) the R14 store overwrites the saved R15.
- Impact: Lost data and wrong stack depth. Exact hardware order to be confirmed against the manual.
- Next stage: FR-AUD-05, FR-AUD-10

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
- Evidence: `INTE ... unimpl`, comment says emulator only. Reproduced: translation fails.
- Impact: Emulation stops and the decompiler warns.
- Next stage: FR-AUD-07

### FR-LIM-002

**Several operations are opaque user operations**

- Category: P-code
- Status: `ACCEPTED_LIMITATION`; severity: Low; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 157-166
- Evidence: Coprocessor (FR60 only, excluded for FR81), LDRES/STRES, INT prelude and `clz`. Behaviour of external hardware cannot be fully modelled; `clz` could be re-evaluated against P-code `lzcount`.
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

**No independent validation of FR81-specific instructions**

- Category: Validation
- Status: `CONFIRMED`; severity: High; architecture: FR81
- Source: [`test/emu_tests.py`](../test/emu_tests.py), [`GHIDRA-RARE.md`](../GHIDRA-RARE.md); lines: 9-19; Limits
- Evidence: Emulator cases use only FR30 shared-core instructions; the decode oracle is GNU fr30.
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
- Status: `NEEDS_INVESTIGATION`; severity: Critical; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 1040-1045
- Evidence: Reproduced P-code is `call [TBR+0x3FC-4*u8]`, an indirect call to the computed address with no load. The source comment uses parentheses elsewhere for memory contents. PS/PC stacking is hidden in a user op.
- Impact: Wrong call graph for software interrupts if the slot holds a pointer.
- Next stage: FR-AUD-07

### FR-AUD-002

**JMP:D, CALL:D and RET:D read the target after the delay slot**

- Category: Delay slots
- Status: `NEEDS_INVESTIGATION`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 997-1037
- Evidence: Reproduced: `JMP:D @R1` with `LDI:8 #0,R1` in the slot jumps to the new R1. Hardware behaviour must be taken from the manual.
- Impact: Possible wrong targets.
- Next stage: FR-AUD-05

### FR-AUD-003

**DIV0S formula for D1**

- Category: Division
- Status: `NEEDS_INVESTIGATION`; severity: High; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 623-629
- Evidence: `D1 = D0 && (Ri < 0)` yields 0 for a non-negative dividend with a negative divisor; a sign XOR would be expected.
- Impact: Signed division may emulate wrongly.
- Next stage: FR-AUD-05

### FR-AUD-004

**DIV2 overwrites Z at the end**

- Category: Division
- Status: `NEEDS_INVESTIGATION`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 661-675
- Evidence: `Z = (MDH == 0)` replaces the Z from the trial add/subtract, which DIV3 consumes.
- Impact: Possible wrong quotient correction.
- Next stage: FR-AUD-05

### FR-AUD-005

**MUL/MULU overflow flag formula**

- Category: Flags
- Status: `NEEDS_INVESTIGATION`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 113-117
- Evidence: V tests overflow of a 64-bit product (`0xFFFF... / val2`) with 32-bit operands.
- Impact: Possible wrong V.
- Next stage: FR-AUD-05

### FR-AUD-006

**ILM is modelled as 4 bits**

- Category: Processor status
- Status: `NEEDS_INVESTIGATION`; severity: Medium; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 143, 148, 1273-1274
- Evidence: `PS[16,4]` and `u8 & 0x0f`; field width must be checked for both CPUs.
- Impact: Interrupt level may be truncated.
- Next stage: FR-AUD-06

### FR-AUD-007

**FPU completeness and semantics**

- Category: FPU
- Status: `NEEDS_INVESTIGATION`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 141-207
- Evidence: Check FMSUBs operand order, FCMPs order and FCR bits, FNEGs signed zero (`0 f- x`), rounding modes and exceptions.
- Impact: Possible wrong FPU results.
- Next stage: FR-AUD-07

### FR-AUD-008

**Special register numbering, FCR/ESR/DBR layout**

- Category: Registers
- Status: `NEEDS_INVESTIGATION`; severity: Medium; architecture: FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc), [`data/languages/fr81.slaspec`](../data/languages/fr81.slaspec); lines: 88-92; 8
- Evidence: Must be compared with the manual.
- Impact: Wrong register names possible.
- Next stage: FR-AUD-06

### FR-AUD-009

**FR81 instruction set versus the manual**

- Category: ISA completeness
- Status: `OPEN`; severity: High; architecture: FR81
- Source: [`data/languages/fr81.slaspec`](../data/languages/fr81.slaspec), [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 21-24
- Evidence: No instruction-by-instruction comparison exists. Includes whether FR81 keeps LDRES/STRES, which currently decode.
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
- Status: `NEEDS_INVESTIGATION`; severity: Low; architecture: FR60, FR81
- Source: [`data/languages/fr60.sinc`](../data/languages/fr60.sinc); lines: 833-836
- Evidence: Reproduced: loaded value plus 4.
- Impact: Edge case.
- Next stage: FR-AUD-05

### FR-AUD-014

**Exception, interrupt and MPU model**

- Category: Exceptions and MPU
- Status: `OPEN`; severity: High; architecture: FR81
- Source: [`data/languages/fr81ext.sinc`](../data/languages/fr81ext.sinc); lines: 1-435
- Evidence: No exception-entry or MPU modelling; RETI pops through SP.
- Impact: Limited analysis of handlers.
- Next stage: FR-AUD-07

### FR-AUD-015

**Release workflow uses a mutable external reference with write permission**

- Category: CI supply chain
- Status: `OPEN`; severity: Medium; architecture: Both
- Source: [`.github/workflows/ghidra-rare-release.yml`](../.github/workflows/ghidra-rare-release.yml); lines: 8-38
- Evidence: `aleph-void/Ghidra-Rare/.../module-release.yml@main` with `contents: write`; its tools are checked out unpinned. A weekly schedule with `check_new` can publish a release if scheduled workflows are enabled in the fork.
- Impact: Unreviewed external changes run in the fork; unexpected releases possible.
- Next stage: FR-AUD-13 or a separate CI task

### FR-AUD-016

**DVRP opinion entry does not match the language definition**

- Category: Importer opinion
- Status: `NEEDS_INVESTIGATION`; severity: Low; architecture: FR60
- Source: [`data/languages/fr60.opinion`](../data/languages/fr60.opinion); lines: 15-17
- Evidence: `processor="fr60" size="16"` versus `FR60`, size 32. The loader hard-codes its own load spec.
- Impact: Entry may be dead.
- Next stage: FR-AUD-09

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
| FPU completeness needs audit | Justified: FR-DEF-001..005, FR-AUD-007 |
| Exception and interrupt semantics need audit | Justified: FR-AUD-001, FR-AUD-014 |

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
