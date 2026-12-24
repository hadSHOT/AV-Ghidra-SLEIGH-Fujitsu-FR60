# References

No third-party PDF is stored in this repository; redistribution terms have not been checked.

Statuses: `NOT_ACCESSED` (link or number seen, content not read), `SNIPPET_ONLY` (title or number seen in search excerpts), `NOT_LOCATED`, `READ`.

| Document | Number / revision | Link | Status |
|---|---|---|---|
| FR81 Family 32-bit Microcontroller Programming Manual | CM71-00105-1E | [fujitsu.com](https://www.fujitsu.com/downloads/CN/fss/services/automotive/FR81S/progfr81-prog-manual-cm71-00105-1e.pdf) (link quoted by third parties, availability unchecked) | `READ` in part: the sections cited in the audit, from a copy supplied by the fork owner (490 pages, first edition August 2009) |
| FR Family 32-bit Microcontroller Instruction Manual | CM71-00101-5E | [third-party listing](https://www.manualsdir.com/manuals/103548/fujitsu-fr-family-32-bit-microcontroller-instruction-manuel-cm71-00101-5e.html) | `READ` in part: the sections behind the shared-core findings, from a copy supplied by the fork owner (314 pages). It does not name FR60 |
| MB91460 Series Hardware Manual | MN705-00001-3v0-E | Owner-supplied copy | `READ` in part: sections 2.2.1 and 4.1–4.3, CPU architecture and pipeline; applicability to individual FR60 instructions remains to be verified | 
| CY91590 Series FR81S Hardware Manual | Not determined | None | `NOT_LOCATED` |
| CY91590 Series datasheet | 002-04727 Rev. *C | [distributor copy](https://www.mouser.com/datasheet/2/100/002-04727_CY91590_Series_FR_Family_FR81S_32_Bit_Mi-1290977.pdf) (that copy is Rev. *B) | `SNIPPET_ONLY` |
| CY91570 Series FR81S Hardware Manual | 002-05574 Rev. *B | [quoted in Infineon Community](https://community.infineon.com/t5/Legacy-microcontrollers/flashing-programmer-of-32bit-MCU-FR81S-series-MB91F725RD/m-p/141490) | `SNIPPET_ONLY` |
| Ghidra documentation, SLEIGH, P-code, compiler specification | Shipped with each Ghidra release (`docs/`) | [NationalSecurityAgency/ghidra](https://github.com/NationalSecurityAgency/ghidra) | `NOT_ACCESSED` in this stage |
| Upstream notes | Baseline commit | [GHIDRA-RARE.md](../GHIDRA-RARE.md), [CREDITS.md](../CREDITS.md) | `READ` |
| uITRON specification linked by the upstream README | CM71-00321-3E (from the file name) | [fujitsu.com](https://www.fujitsu.com/downloads/MICRO/fma/pdfmcu/resofrke-cm71-00321-3e.pdf) | `NOT_ACCESSED` |

FR-AUD-02 should also establish whether an FR60-specific manual differs from CM71-00101-5E.
