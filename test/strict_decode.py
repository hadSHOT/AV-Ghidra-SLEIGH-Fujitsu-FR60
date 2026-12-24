#!/usr/bin/env python3
"""Strict baseline reproduction; normalization is not P-code validation."""
import argparse
import json
from pathlib import Path
from collections import Counter
from compare import exact_norm, sem_norm

EXPECTED = {
    ("fr60", "first"): dict(both_decode=192882, exact=192882, semantic=192882, ghidra_only=0, ref_only=1020),
    ("fr60", "fuzz"): dict(both_decode=98100, exact=98092, semantic=98100, ghidra_only=0, ref_only=512),
    ("fr81", "first"): dict(both_decode=192690, exact=192690, semantic=192690, ghidra_only=1143),
}

def load(path, count):
    rows = {}
    for line in Path(path).read_text().splitlines():
        off, length, *tail = line.split(maxsplit=2)
        off, length = int(off, 16), int(length)
        if off in rows or off % 6 or not 0 <= off < count * 6:
            raise ValueError(f"{path}: invalid or duplicate offset {off:x}")
        if length not in (0, 2, 4, 6) or not tail:
            raise ValueError(f"{path}: invalid row {line}")
        rows[off] = length, tail[0]
    if len(rows) != count:
        raise ValueError(f"{path}: expected {count} rows, got {len(rows)}")
    return rows

def main():
    p = argparse.ArgumentParser()
    p.add_argument("language", choices=["fr60", "fr81"])
    p.add_argument("corpus", choices=["first", "fuzz"])
    p.add_argument("ghidra")
    p.add_argument("reference")
    a = p.parse_args()
    count = 196608 if a.corpus == "first" else 100000
    g, o = load(a.ghidra, count), load(a.reference, count)
    c = Counter()
    for off, (ol, ot) in o.items():
        gl, gt = g[off]
        gbad = gl == 0
        obad = ol == 0 or ot.startswith("(bad)") or "*unknown*" in ot
        if gbad and obad:
            c["both_reject"] += 1
        elif gbad:
            c["ref_only"] += 1
        elif obad:
            c["ghidra_only"] += 1
        else:
            c["both_decode"] += 1
            if gl == ol and exact_norm(gt) == exact_norm(ot):
                c["exact"] += 1
                c["semantic"] += 1
            elif gl == ol and sem_norm(gt) == sem_norm(ot):
                c["semantic"] += 1
    expected = EXPECTED.get((a.language, a.corpus))
    failures = {k: {"expected": v, "actual": c[k]} for k, v in (expected or {}).items() if c[k] != v}
    print(json.dumps({"language": a.language, "corpus": a.corpus, "slots": count,
                      "counts": dict(c), "baseline": "unreported" if expected is None else "mismatch" if failures else "matched",
                      "failures": failures}, indent=2))
    return int(bool(failures))

if __name__ == "__main__":
    raise SystemExit(main())
