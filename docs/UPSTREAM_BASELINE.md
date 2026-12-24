# Upstream baseline

Recorded on 2026-12-24.

| Item | Value |
|---|---|
| Direct upstream | `aleph-void/AV-Ghidra-SLEIGH-Fujitsu-FR60` |
| Original project | `desrdev/ghidra-fr60`, commit `02c151866e6b34a804fedc2b9f0c4736aadac69b` (per CREDITS.md) |
| Branch | `ghidra-rare` |
| Baseline commit | `cc91ae7f3085f2e64f9ce07a1038fd4b8ed5d477` |
| Tag on that commit | `ghidra-rare-v1.0.0` (upstream only) |
| License | Apache-2.0, Copyright 2022 Darren Thompson ([LICENSE](../LICENSE)) |

## Fork versus upstream

- `origin/ghidra-rare` and `upstream/ghidra-rare` point to the same commit: 0 ahead, 0 behind. No synchronisation was performed.
- The fork has only `ghidra-rare`; upstream also has `main` at `02c1518`.
- The fork has no tags and no release asset for `ghidra-rare-v1.0.0`.
- No `refs/pull/*` refs were advertised by either repository, which indicates no pull requests existed. The GitHub API was rate-limited, so this was not confirmed through it.

## Structure

| Path | Content |
|---|---|
| `data/languages/` | SLEIGH, ldefs, pspec, cspec, DWARF, opinions |
| `data/patterns/` | Function start patterns |
| `src/main/java/fr60/` | Loader and analyzer |
| `ghidra_scripts/` | Two scripts |
| `test/` | Decode, coverage, emulator and real-binary checks |
| `.github/workflows/` | Build and release workflows |

## Ghidra versions

| Source | Versions |
|---|---|
| readme (inherited section), GHIDRA-RARE.md | Tested on 12.1.4 |
| `main.yml` | 12.0, 12.0.4 |
| Release workflow | Three newest releases at run time |
| Upstream release `ghidra-rare-v1.0.0` | 12.1.3, 12.1.4, 12.2 |

The 12.2 zip was downloaded and its SHA-256 (`c86ab9826980cc839d86d6a80b428adcb49eeea026e9ee8bfe510c4ace9ab68a`) matches `SHA256SUMS`. Its `.sinc`, `.slaspec`, `.ldefs`, `.opinion`, `.cspec`, `.pspec` and `.dwarf` files match the baseline (ignoring line endings), and it contains `fr60.sla` and `fr81.sla`. It was **not** installed or run.

Upstream releases also include tags `v0.1`, `v0.2`, `v1.0`, `v1.1`, `v1.2` from the original history.

## Test figures

| Figure claimed in GHIDRA-RARE.md | Reproduced here | Note |
|---|---|---|
| FR60: 251/258 constructors reached | No | Reachability is not ISA completeness |
| FR81: 401/408 constructors reached | No | Same |
| 6 ELF files, 3,523 functions, 257,785 instructions | No | Needs an FR30 toolchain; `build-toolchain.sh` is missing (FR-DEF-011) |
| 0 decompilation failures or timeouts | No | Would not prove semantic correctness |
| 9/9 emulator cases FR60; 9/9 FR81 | No | FR81 runs the same shared-core cases |
| FR30 decode comparison (192,882 shared slots) | No | Needs GNU binutils |

Independently done here: both `.slaspec` files compile with the Sleigh compiler from `pypcode` 4.1.0 (warnings: 4 and 6 NOP constructors). Full reproduction is FR-AUD-01.

## Known limitations declared upstream

Coprocessor operations are user operations; FR81-only semantics and real firmware were not checked against an independent reference; ELF auto-selection picks FR60; the DVRP loader was not tested on a free image.

## Build infrastructure

| Topic | Finding |
|---|---|
| `main.yml` | Runs on every push, pull request and manual dispatch; builds 12.0 and 12.0.4; uploads artifacts; does not publish. Third-party actions are pinned to tags, not commits |
| Release workflow | Push and PR on `ghidra-rare`, tags `ghidra-rare-v*`, Mondays 06:17 UTC, manual; calls `aleph-void/Ghidra-Rare/.github/workflows/module-release.yml@main` |
| Permissions | Top level `contents: read`; the job raises to `contents: write` |
| Publication | Only for tag refs, or when the weekly/`check_new` run finds no release for the newest Ghidra |
| Fork behaviour | This fork has no releases, so an enabled scheduled run would publish one. Scheduled workflows are disabled by default in forks; the current setting was not checked |
| External inputs at run time | Workflow and `tools/` scripts from the mutable `main` of `aleph-void/Ghidra-Rare`; Ghidra downloads from GitHub |
| Local build | `gradle buildExtension` with `GHIDRA_INSTALL_DIR` (see readme) |
| Local tests | `test/run-tests.sh`; needs `GHIDRA_INSTALL_DIR`, `SLOTDIS` and `fr30-elf` binutils |

Opening a pull request with base `ghidra-rare` in this fork does not satisfy the publication condition.
