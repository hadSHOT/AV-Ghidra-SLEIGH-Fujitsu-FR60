# FR-AUD-01.6R — Real binary investigation

Initial evidence: PR run 51815896779, artifact 17860622949, commit 00b5974130edb32aa262776af215a330e6373473.
ZIP SHA-256: c1cb446c6a677765d1fe5aba96af6a79e5ad533a81837232c0904894814f7d29.
ZIP CRC verification passed. This is a failing diagnostic baseline, not an accepted regression allowance.

| Sample | Functions | Decompile OK | Failed |
|---|---:|---:|---:|
| O2_lua | 1054 | 1000 | 54 |
| O2_zlib_example | 316 | 291 | 25 |
| O2_zlib_minigzip | 334 | 302 | 32 |
| Os_lua | 1153 | 1118 | 35 |
| Os_zlib_example | 324 | 305 | 19 |
| Os_zlib_minigzip | 342 | 322 | 20 |
| Total | 3523 | 3338 | 185 |

No decompilation timeouts. Historical upstream reported zero failures.
Sample hashes from the artifact:
```
f9a89b4b742134cf739a31321380f996d7bbcc20f49923162be4282819356e02  O2_lua.elf
2432cd12f857459c39259b8e07ba539c0f8ab5dd654b13b24d67cd0d84610f62  O2_zlib_example.elf
77b0c04b4c2510c8027881cdc4400501bfc3343ef07f9185ca06c3603533e83f  O2_zlib_minigzip.elf
e4076c26c97ef700a194977d272bdf603c797ee2717e3434a7f0606d15aac194  Os_lua.elf
ccaff0283b961ef6ddb386e7d380958a639dd10ca24129af887923efaec93cdf  Os_zlib_example.elf
cf968395817bcc9d92d9f73abd9048de230c254178711f0cf5d3c186242cc5d7  Os_zlib_minigzip.elf
2427e4ca2b1ada44117972219d29a2d58b180e522d1728abb655cfb5dac3e88e  zlib_deflate.o
993a8046706b91e950c1e85aaae0ab7ee689472b19f41a51925beceed4f891c1  zlib_inflate.o
```

The differential workflow builds samples once per run and distributes the same verified bytes to Ghidra 12.0, 12.0.4, 12.1.4 and 12.2. Newly built samples are not assumed byte-identical to the historical artifact. Strict decompilation failures remain failures. Root cause, version dependence and relation to FR-DEF-014 remain open. No production SLEIGH changes are authorized by this investigation.

## Work items

- 01.6R.1: initial evidence recorded.
- 01.6R.2: retry and fallback download implementation; CI verification pending.
- 01.6R.3: installed toolchain cache pending.
- 01.6R.4: four-version matrix implemented; results pending.
- 01.6R.5: automated differential report pending.
- 01.6R.6–8: minimal delay-slot reproducer, root cause and regression tests pending.
