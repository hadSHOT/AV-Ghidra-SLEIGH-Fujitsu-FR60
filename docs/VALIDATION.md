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
