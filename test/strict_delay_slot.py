"""Validate DelaySlotCheck TSV evidence; not an execution oracle."""
import argparse
import json
from pathlib import Path


def validate(case, language, path):
    rows = Path(path).read_text().splitlines()
    if not rows or rows[-1] != "END":
        raise ValueError("missing END")
    header = rows[0].split("\t")
    if len(header) != 3 or header[:2] != ["LANGUAGE", language + ":BE:16:default"]:
        raise ValueError("wrong language")
    instructions, counts, ops, flows, entries, blocks = {}, {}, {}, {}, {}, {}
    edges = []
    def addr(s):
        return int(s, 16)
    def unique(table, key, value):
        if key in table:
            raise ValueError(f"duplicate record: {key}")
        table[key] = value
    widths = {"ENTRY":4, "INS":9, "FLOWS":3, "PCODE_COUNT":3,
              "PCODE":4, "BLOCK":4, "EDGE":5}
    for line in rows[1:-1]:
        fields = line.split("\t")
        kind = fields[0]
        if len(fields) != widths.get(kind, -1):
            raise ValueError(f"invalid record: {line}")
        a = addr(fields[1])
        if kind == "ENTRY":
            if any(x not in ("true", "false") for x in fields[2:]):
                raise ValueError("invalid entry status")
            unique(entries, a, fields[2:])
        elif kind == "INS":
            length, raw, depth = int(fields[2]), bytes.fromhex(fields[3]), int(fields[4])
            if a % 2 or length not in (2,4,6) or len(raw) != length or depth < 0:
                raise ValueError("invalid instruction")
            if fields[5] not in ("true", "false"):
                raise ValueError("invalid slot flag")
            unique(instructions, a, (length, raw, depth, fields[5]))
        elif kind == "PCODE_COUNT":
            unique(counts, a, int(fields[2]))
        elif kind == "PCODE":
            unique(ops, (a, int(fields[2])), fields[3])
        elif kind == "FLOWS":
            unique(flows, a, fields[2])
        elif kind == "BLOCK":
            lo, hi = map(addr, fields[2:])
            if not lo <= a <= hi:
                raise ValueError("invalid block range")
            unique(blocks, a, (lo, hi))
        elif kind == "EDGE":
            edges.append((a, addr(fields[2]), addr(fields[3]), fields[4]))
    if set(counts) != set(instructions) or set(flows) != set(instructions):
        raise ValueError("incomplete instruction evidence")
    if any(n < 0 for n in counts.values()) or set(ops) != {
            (a, i) for a, n in counts.items() for i in range(n)}:
        raise ValueError("incomplete p-code evidence")
    if any(a not in blocks for a, _, _, _ in edges):
        raise ValueError("edge source block missing")
    base, raw = case["base"], bytes.fromhex(case["hex"])
    if set(entries) != set(case.get("entries", [base])):
        raise ValueError("entry set mismatch")
    issues = []
    end = -1
    for a, (length, data, depth, slot) in sorted(instructions.items()):
        if a < end:
            issues.append(f"overlapping instruction at {a:x}")
        end = a + length
        if base <= a < base + len(raw) and data != raw[a-base:a-base+length]:
            issues.append(f"fixture byte mismatch at {a:x}")
    for a, status in entries.items():
        if status[1] != "true" or a not in instructions:
            issues.append(f"missing entry instruction at {a:x}")
    if case["expected"] is not None:
        branch_length = len(raw) - 2
        branch = instructions.get(base)
        slot = instructions.get(base + branch_length)
        if branch is None or branch[0] != branch_length or branch[2] != 1:
            issues.append("unexpected delayed branch boundary or depth")
        if slot is None or slot[0] != 2 or slot[3] != "true":
            issues.append("missing or invalid delay slot")
    return dict(id=case["id"], language=language, instructions=len(instructions),
                pcode_ops=len(ops), blocks=len(blocks), edges=len(edges),
                diagnostic=case["expected"] is None, issues=issues,
                execution_verified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    if manifest["schema"] != 1:
        raise ValueError("unsupported schema")
    reports = []
    expected = set()
    for case in manifest["cases"]:
        for lang in case["languages"]:
            name = f'{case["id"]}.{lang}.tsv'
            if name in expected:
                raise ValueError("duplicate manifest target")
            expected.add(name)
            try:
                reports.append(validate(case, lang, args.evidence / name))
            except (ValueError, OSError) as exc:
                reports.append(dict(id=case["id"], language=lang,
                                    structural_error=str(exc)))
    extra = sorted(p.name for p in args.evidence.glob("*.tsv") if p.name not in expected)
    args.output.write_text(json.dumps(dict(schema=1, reports=reports,
                                           unexpected_files=extra), indent=2)+"\n")
    return int(bool(extra or any(r.get("structural_error") or r.get("issues")
                                 for r in reports)))


if __name__ == "__main__":
    raise SystemExit(main())
