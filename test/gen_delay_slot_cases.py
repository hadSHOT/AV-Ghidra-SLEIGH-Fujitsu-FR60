"""Generate deterministic architecture-derived delay-slot fixtures."""
import argparse
import json
from pathlib import Path

BASE = 0x1000
SOURCE = Path(__file__).with_name("delay_slot_cases.json")


def integer_conditions(n, z, v, c):
    return (True, False, z, not z, c, not c, n, not n,
            v, not v, n != v, n == v, z or n != v,
            not z and n == v, c or z, not c and not z)


def generate(source=SOURCE):
    data = json.loads(Path(source).read_text())
    if data["schema"] != 1:
        raise ValueError("unsupported fixture schema")
    cases = list(data["cases"])
    for flags in range(16):
        n, z, v, c = ((flags >> bit) & 1 for bit in (3, 2, 1, 0))
        initial = dict(N=n, Z=z, V=v, C=c, R2=0)
        for cc, taken in enumerate(integer_conditions(n, z, v, c)):
            cases.append(dict(id=f"DS-006-{cc:X}-{flags:X}",
                languages=["fr60", "fr81"], base=BASE,
                hex=f"{0xf003 | (cc << 8):04x}c012",
                initial=initial.copy(),
                expected=dict(initial, PC=BASE + (8 if taken else 4), R2=1),
                reference="CM71-00105-1E 7.20"))
    for cc in range(16):
        for fcc in (1, 2, 4, 8):
            taken = cc == 15 or bool(cc & fcc)
            cases.append(dict(id=f"DS-008-{cc:X}-{fcc:X}",
                languages=["fr81"], base=BASE,
                hex=f"{0x17f0 | cc:04x}0003c012",
                initial=dict(FCR=fcc << 28, R2=0),
                expected=dict(FCR=fcc << 28, R2=1,
                              PC=BASE + (10 if taken else 6)),
                reference="CM71-00105-1E 7.66"))
    seen = set()
    for case in cases:
        name = case["id"]
        raw = bytes.fromhex(case["hex"])
        if (name in seen or not name.startswith("DS-") or
                not all(ch.isalnum() or ch == "-" for ch in name) or
                not raw or len(raw) % 2 or case["base"] % 2 or
                not case["languages"] or
                len(set(case["languages"])) != len(case["languages"]) or
                not set(case["languages"]) <= {"fr60", "fr81"}):
            raise ValueError(f"invalid fixture: {name}")
        seen.add(name)
    return cases


def write_cases(output, source=SOURCE):
    cases = generate(source)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for case in cases:
        (output / (case["id"] + ".bin")).write_bytes(bytes.fromhex(case["hex"]))
    (output / "manifest.json").write_text(
        json.dumps(dict(schema=1, cases=cases), indent=2) + "\n")
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    write_cases(args.output)
