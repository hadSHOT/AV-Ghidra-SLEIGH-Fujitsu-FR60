#!/usr/bin/env python3
"""Compare evidence directories (extracted CI artifacts); never waive strict gates."""
import argparse
import hashlib
import json
import re
from pathlib import Path

VERSIONS = ("12.0", "12.0.4", "12.1.4", "12.2")
NAMES = tuple(f"{opt}_{name}.elf" for opt in ("O2", "Os")
              for name in ("lua", "zlib_example", "zlib_minigzip"))

def listing(path):
    result = {}
    for line in path.read_text().splitlines():
        address, raw, mnemonic = line.split(maxsplit=2)
        addr = int(address, 16)
        data = bytes.fromhex(raw)
        if addr in result or addr % 2 or len(data) not in (2, 4, 6):
            raise ValueError(f"invalid listing row: {path}: {line}")
        result[addr] = (raw, mnemonic)
    if not result:
        raise ValueError(f"empty listing: {path}")
    return result

def manifest(path):
    rows = {}
    for line in path.read_text().splitlines():
        digest, name = line.split()
        if name in rows or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("invalid manifest")
        rows[name] = digest
    if set(rows) != set(NAMES) | {"zlib_inflate.o", "zlib_deflate.o"}:
        raise ValueError("unexpected manifest files")
    return rows


def failure_details(text):
    headers = list(re.finditer(r"^==== (.+?) @ ([0-9a-fA-F]+)  \(", text, re.M))
    result = []
    for i, header in enumerate(headers):
        body = text[header.end():headers[i+1].start() if i+1 < len(headers) else len(text)]
        marker = re.search(r"^DECOMPILE FAILED: (.*)", body, re.M)
        if not marker:
            continue
        message = body[marker.start():].split("DECOMPILE FAILED:", 1)[1].strip()
        category = ("overlapping_input_varnodes" if "Overlapping input varnodes" in message
                    else "bad_instruction_count" if "Bad instruction count exceeded" in message
                    else "timeout" if "timeout" in message.lower() else "other")
        pairs = re.findall(r"Instruction at \(ram,0x([0-9a-fA-F]+)\) overlaps instruction at \(ram,0x([0-9a-fA-F]+)\)", body)
        result.append(dict(function=header.group(1), address=header.group(2),
                           category=category, message=message, overlaps=pairs))
    return result

def compare(root):
    base = root / "12.1.4"
    expected = manifest(base / "sample-sha256.txt")
    report = {}
    for version in VERSIONS:
        directory = root / version
        if manifest(directory / "sample-sha256.txt") != expected:
            raise ValueError(f"sample manifest mismatch: {version}")
        samples = {}
        for name in NAMES:
            p = directory / "analysis" / name
            q = base / "analysis" / name
            def suffix(path, ext):
                return Path(str(path) + ext)
            if hashlib.sha256(suffix(p, ".img").read_bytes()).digest() != hashlib.sha256(suffix(q, ".img").read_bytes()).digest():
                raise ValueError(f"image mismatch: {version}/{name}")
            old, new = listing(suffix(q, ".lst")), listing(suffix(p, ".lst"))
            summary = suffix(p, ".sum").read_text()
            m = re.search(r"decompile: (\d+) ok, (\d+) failed, (\d+) timed out", summary)
            if not m:
                raise ValueError(f"missing decompilation summary: {p}")
            ok, failed, timeout = map(int, m.groups())
            errors = failure_details(suffix(p, ".c").read_text())
            if len(errors) != failed + timeout:
                raise ValueError(f"failure accounting mismatch: {p}")
            count = re.search(r"^instructions: (\d+)", summary, re.M)
            if not count or int(count.group(1)) != len(new):
                raise ValueError(f"instruction accounting mismatch: {p}")
            samples[name] = dict(ok=ok, failed=failed, timeout=timeout,
                errors=errors, instructions=len(new),
                overlap_messages=re.findall(r"Instruction at \(ram,0x([0-9a-fA-F]+)\) overlaps instruction at \(ram,0x([0-9a-fA-F]+)\)", suffix(p, ".c").read_text()),
                removed={f"{a:08x}": old[a] for a in sorted(old.keys()-new.keys())},
                added={f"{a:08x}": new[a] for a in sorted(new.keys()-old.keys())},
                changed={f"{a:08x}": [old[a],new[a]] for a in sorted(old.keys() & new.keys()) if old[a]!=new[a]})
        report[version] = samples
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(compare(args.root), indent=2) + "\n")
