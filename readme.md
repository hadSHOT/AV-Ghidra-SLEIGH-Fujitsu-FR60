Fujitsu FR60 Ghidra Plugin
----
## About this fork

This fork ([hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60](https://github.com/hadSHOT/AV-Ghidra-SLEIGH-Fujitsu-FR60)) develops the Ghidra processor extension for Fujitsu FR60 and FR81. Lineage: [desrdev/ghidra-fr60](https://github.com/desrdev/ghidra-fr60) (original author Darren Thompson) → [aleph-void/AV-Ghidra-SLEIGH-Fujitsu-FR60](https://github.com/aleph-void/AV-Ghidra-SLEIGH-Fujitsu-FR60) (Ghidra-Rare corrections and tests) → this fork. License: [Apache-2.0](LICENSE). See [CREDITS.md](CREDITS.md).

Goals: preserve and improve FR60; verify FR81 completeness and correctness; establish documented FR81/FR81S compatibility; validate encodings and P-code; extend tests without FR60 regressions; keep changes mergeable upstream. FR30, FR80 and other generations are out of mandatory scope.

| Target | Status |
|---|---|
| FR60 | Decode and constructor coverage reproduced; emulator reproduction pending. Interrupt, division, delay-slot (`JMP:D`, `CALL:D`), flag and ILM defects are confirmed against the FR Family manual, which does not name FR60; see [confirmation by architecture](docs/AUDIT.md#confirmation-by-architecture). |
| FR81 | **Do not rely on FPU semantics.** FLDM, FSTM, FLD/FST displacement and FsTOi defects are confirmed, as is a wrong INT model; FPU decode regression tests exist; FPU semantics are not validated. |
| FR81S | Not validated. It is not assumed to be a separate ISA. |

Known limitations include: INTE has no P-code; ELF import selects FR60, so choose FR81 manually; coprocessor operations are opaque. The full list is in the [audit register](docs/AUDIT.md).

Releases for this code base, including a Ghidra 12.2 build, are published by [aleph-void](https://github.com/aleph-void/AV-Ghidra-SLEIGH-Fujitsu-FR60/releases/tag/ghidra-rare-v1.0.0). This fork has no releases of its own. The text below is the inherited upstream README.

Documentation: [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md) · [Upstream baseline](docs/UPSTREAM_BASELINE.md) · [Architecture](docs/ARCHITECTURE.md) · [Audit](docs/AUDIT.md) · [Validation](docs/VALIDATION.md) · [References](docs/REFERENCES.md)

Build and decode evidence: [Validation](docs/VALIDATION.md). Golden baselines preserve known defects; see [Baseline policy](docs/BASELINE_POLICY.md) and [Review register](docs/REVIEW.md).

## Upstream README

Ghidra-Rare fork: the FR60/FR81 languages and public-source binary results are documented in
[GHIDRA-RARE.md](GHIDRA-RARE.md), with original authorship in [CREDITS.md](CREDITS.md).
Install the Ghidra 12 release zip from the upstream release page.

> Fork note: this fork has no releases yet. For Ghidra 12.2 use `ghidra_12.2_PUBLIC_20261025_FR60.zip` from the
> [aleph-void release ghidra-rare-v1.0.0](https://github.com/aleph-void/AV-Ghidra-SLEIGH-Fujitsu-FR60/releases/tag/ghidra-rare-v1.0.0).

This repository contains a plugin for Ghidra that enables decompilation support for FR60 processors from Fujitsu. In
particular this project targets the MB91302A used in the PlayStation PSX. It includes a loader for the DVRP firmware
used in the PSX to help automatically setup memory ranges.

There is no reason why this plugin cannot be used with other processors from this instruction family, however some
functionality may be unimplemented, specifically the Co-Processor logic is completely stubbed out in this plugin.

## Building
CI builds Ghidra 12.0, 12.0.4 and 12.1.4 with Java 21, and 12.2 with Java 25. Full decode regression testing runs on 12.2 only. Older-version runtime compatibility is not established. Use the Gradle wrapper bundled with
the target Ghidra install so the build matches Ghidra's required Gradle version.
```shell
export GHIDRA_INSTALL_DIR=/path/to/ghidra_12.1.4_PUBLIC
"$GHIDRA_INSTALL_DIR/support/gradle/gradlew" buildExtension \
  -PGHIDRA_INSTALL_DIR="$GHIDRA_INSTALL_DIR"
```

## Installing
> Fork note: the link below is the original project by Darren Thompson. For Ghidra 12.2 use the upstream release named above.

Builds are distributed on the [RELEASES](https://github.com/desrdev/ghidra-fr60/releases) page. These can be installed
directly into Ghidra by selecting `File -> Install Extensions` from the main Ghidra UI.

The installation includes support for the FR60 instruction set, as well as a file loader that can detect DVRP UDM
containers and raw flash images. The loader parses the image headers and automatically maps the firmware into the
expected FR60 memory ranges.

The decompiler will also automatically identify function calls that align with the Fujitsu C/C++ compiler's output,
however given hand rolled assembly was commonly used, not all functions will be correctly identified.

There is also an included script, `ResolveUTronSyscalls`, which will scan the application and identify the standard Fujitsu μTron syscalls,
automatically naming these syscalls. The function definition of each syscall is defined in the Fujitsu documentation
[HERE](https://www.fujitsu.com/downloads/MICRO/fma/pdfmcu/resofrke-cm71-00321-3e.pdf).

For systems where the internal mask ROM has been dumped separately, the included `LoadInternalMaskRomScript` script can
write that raw dump into the existing `Internal ROM` block at `0x000ff000`.

Would be great to have a way to automatically load these function signatures with this script, contributions welcome!
