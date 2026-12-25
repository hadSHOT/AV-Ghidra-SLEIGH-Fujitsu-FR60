#!/usr/bin/env python3
"""Exact output regression gate; fingerprints are not an ISA oracle."""
import argparse
import hashlib
import gzip
import json
from pathlib import Path

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate(data, count):
    rows = data.splitlines()
    if len(rows) != count:
        raise ValueError(f"expected {count} slots, got {len(rows)}")
    for i, row in enumerate(rows):
        offset, length, instruction = row.split(maxsplit=2)
        if int(offset, 16) != i * 6 or length not in (b"0", b"2", b"4", b"6"):
            raise ValueError(f"invalid slot {i}")
        if (length == b"0") != (instruction == b"BAD"):
            raise ValueError(f"invalid rejection at slot {i}")
    return rows

def compare(data, count, expected):
    validate(data, count)
    return digest(data) == expected

def run(directory, manifest, reference=None):
    result = {}
    for corpus, (sha, count) in manifest["corpora"].items():
        raw = (directory / (corpus+".bin")).read_bytes()
        if len(raw) != count*6 or digest(raw) != sha:
            raise ValueError(f"corpus mismatch: {corpus}")
    for name, sha in manifest["decodes"].items():
        corpus = name.split("-", 1)[1]
        count = manifest["corpora"][corpus][1]
        data = (directory / (name+".txt")).read_bytes()
        entry = {"expected":sha, "actual":digest(data), "matched":compare(data,count,sha)}
        if reference is not None:
            old = gzip.decompress((reference / (name+".txt.gz")).read_bytes())
            if not compare(old,count,sha):
                raise ValueError(f"unapproved reference: {name}")
            raw = (directory / (corpus+".bin")).read_bytes()
            changes = 0
            with (directory / (name+".golden-diff.jsonl")).open("w") as stream:
                for i,(before,after) in enumerate(zip(old.splitlines(),data.splitlines())):
                    if before != after:
                        changes += 1
                        stream.write(json.dumps({"offset":i*6,"bytes":raw[i*6:i*6+6].hex(),"before":before.decode(),"after":after.decode()})+"\n")
            entry["changed_slots"] = changes
        result[name] = entry
    (directory/"golden-results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
    return all(x["matched"] for x in result.values())

def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    p.add_argument("--manifest",type=Path,default=Path(__file__).with_name("golden_decode_manifest.json"))
    p.add_argument("--reference",type=Path,default=Path(__file__).with_name("baseline"))
    a=p.parse_args()
    return int(not run(a.directory,json.loads(a.manifest.read_text()),a.reference))

if __name__ == "__main__":
    raise SystemExit(main())
