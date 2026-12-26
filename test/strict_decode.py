#!/usr/bin/env python3
"""Strict baseline reproduction; normalization is not P-code validation."""
import argparse
import json
import re
from pathlib import Path
from collections import Counter
from compare import exact_norm, sem_norm

EXPECTED = {
    ("fr60", "first"): dict(both_decode=192882, exact=192882, semantic=192882, ghidra_only=0, ref_only=1020),
    ("fr60", "fuzz"): dict(both_decode=98100, exact=98092, semantic=98100, ghidra_only=0, ref_only=512),
    ("fr81", "first"): dict(both_decode=193098, exact=192690, semantic=192690, ghidra_only=1143, ref_only=804, both_reject=1563, reference_operand_unknown=408),
    # Observed in CI run 51658706604, not an independent FR81 oracle.
    ("fr81", "fuzz"): dict(both_decode=98202, exact=97979, semantic=97987, ghidra_only=566, ref_only=410, both_reject=822, reference_operand_unknown=215),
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

def unknown_operand(gl, gt, ol, ot):
    if gl != ol or "???" not in ot:
        return False
    # Match the entire normalized instruction except explicit unknown operands.
    # Do not hide mnemonic, length or known operand differences.
    pattern = re.escape(exact_norm(ot)).replace(re.escape("???"), r"(?:bp|fcr|esr|dbr)")
    return re.fullmatch(pattern, exact_norm(gt)) is not None

def main():
    p = argparse.ArgumentParser()
    p.add_argument("language", choices=["fr60", "fr81"])
    p.add_argument("corpus", choices=["first", "fuzz"])
    p.add_argument("ghidra")
    p.add_argument("reference")
    p.add_argument("--binary", type=Path)
    p.add_argument("--details", type=Path)
    a = p.parse_args()
    count = 196608 if a.corpus == "first" else 100000
    g, o = load(a.ghidra, count), load(a.reference, count)
    c = Counter()
    raw = a.binary.read_bytes() if a.binary else None
    if raw is not None and len(raw) != count * 6:
        raise ValueError("invalid corpus size")
    details = []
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
            else:
                category = "reference_operand_unknown" if a.language == "fr81" and unknown_operand(gl, gt, ol, ot) else "decode_mismatch"
                c[category] += 1
                details.append(dict(offset=f"{off:08x}", slot_bytes=raw[off:off+6].hex() if raw is not None else None,
                                    category=category, ghidra_length=gl, reference_length=ol,
                                    ghidra=gt, reference=ot))
    if a.details:
        a.details.write_text("".join(json.dumps(row) + "\n" for row in details))
    c["decode_mismatch"] += 0
    c["reference_operand_unknown"] += 0
    expected = EXPECTED.get((a.language, a.corpus))
    failures = {k: {"expected": v, "actual": c[k]} for k, v in (expected or {}).items() if c[k] != v}
    if c["decode_mismatch"]:
        failures["decode_mismatch"] = {"expected": 0, "actual": c["decode_mismatch"]}
    print(json.dumps({"language": a.language, "corpus": a.corpus, "slots": count,
                      "counts": dict(c), "baseline": "unreported" if expected is None else "mismatch" if failures else "matched",
                      "failures": failures}, indent=2))
    return int(bool(failures))

if __name__ == "__main__":
    raise SystemExit(main())
