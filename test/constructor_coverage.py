#!/usr/bin/env python3
"""Measure full-tree constructor reachability, not ISA correctness."""
import argparse
import csv
import json
from pathlib import Path

EXPECTED = {"fr81": (408, 401), "fr60": (258, 251)}

def load(path, slots, full=False):
    rows = {}
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != (["table"] if full else []) + ["id", "source", "line", "hits", "first_offset"]:
            raise ValueError(f"{path}: invalid header")
        for row in reader:
            ident = (row["table"], int(row["id"])) if full else ("instruction", int(row["id"]))
            hits = int(row["hits"])
            line = int(row["line"])
            offset = row["first_offset"]
            if ident in rows or ident[1] < 0 or hits < 0 or hits > slots:
                raise ValueError(f"{path}: invalid constructor {ident}")
            if (hits == 0) != (offset == "-"):
                raise ValueError(f"{path}: inconsistent first offset")
            if hits and not (0 <= int(offset, 16) < slots * 6 and int(offset, 16) % 6 == 0):
                raise ValueError(f"{path}: invalid first offset")
            rows[ident] = (row["source"], line, hits, offset)
    if not rows:
        raise ValueError(f"{path}: empty registry")
    return rows

def report(directory, lang):
    registries = {}
    for corpus, slots in (("first", 196608), ("fuzz", 100000)):
        stem = directory / f"{lang}-{corpus}"
        rows = load(Path(str(stem) + ".txt.constructors.tsv"), slots)
        counts = json.loads(stem.with_suffix(".json").read_text())["counts"]
        if sum(r[2] for r in rows.values()) != counts["both_decode"] + counts.get("ghidra_only", 0):
            raise ValueError(f"{stem}: constructor hits do not account for decoded slots")
        full = load(Path(str(stem) + ".txt.all-constructors.tsv"), slots, full=True)
        if {k:v for k,v in full.items() if k[0]=="instruction"} != rows:
            raise ValueError(f"{stem}: root and full-tree reports disagree")
        decoded = counts["both_decode"] + counts.get("ghidra_only", 0)
        if any(r[2] > decoded for r in full.values()):
            raise ValueError(f"{stem}: impossible constructor hit count")
        registries[corpus] = full
    first, fuzz = registries["first"], registries["fuzz"]
    if {i: r[:2] for i, r in first.items()} != {i: r[:2] for i, r in fuzz.items()}:
        raise ValueError(f"{lang}: constructor registries differ")
    rows = []
    for i, (source, line, hits, offset) in sorted(first.items()):
        other = fuzz[i]
        rows.append(dict(table=i[0], id=i[1], source=source, line=line, first_hits=hits,
                         fuzz_hits=other[2], first_offset=offset, fuzz_offset=other[3]))
    missing = [r for r in rows if not r["first_hits"] and not r["fuzz_hits"]]
    total, reached = len(rows), len(rows) - len(missing)
    result = dict(language=lang, total=total, reached=reached,
                  first_reached=sum(r[2]>0 for r in first.values()),
                  fuzz_reached=sum(r[2]>0 for r in fuzz.values()),
                  expected_total=EXPECTED[lang][0], expected_reached=EXPECTED[lang][1],
                  baseline_matched=(total, reached)==EXPECTED[lang],
                  not_observed=missing, constructors=rows)
    (directory / f"{lang}-coverage.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="constructors"}, indent=2))
    return result["baseline_matched"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    results = [report(args.directory, lang) for lang in ("fr81", "fr60")]
    return 0 if all(results) else 1

if __name__ == "__main__":
    raise SystemExit(main())
