"""Prepare isolated raw images and exact target manifests for delay-slot batches."""
import argparse
import json
from pathlib import Path

from gen_delay_slot_cases import generate

LANGUAGES = ("fr60", "fr81")
# Include every hand-written fixture (including multiple entries) plus generated
# conditional branches with both taken and not-taken outcomes.
SMOKE_GENERATED = {"DS-006-2-0", "DS-006-2-4", "DS-008-1-1", "DS-008-1-2"}


def select_cases(mode):
    cases = generate()
    if mode == "full":
        return cases
    if mode != "smoke":
        raise ValueError(f"unknown mode: {mode}")
    return [c for c in cases if not c["id"].startswith(("DS-006-", "DS-008-"))
            or c["id"] in SMOKE_GENERATED]


def prepare(output, mode):
    output = Path(output)
    cases = select_cases(mode)
    # The caller creates a fresh output directory; refuse stale subdirectories.
    for folder in ("cases", "images", "evidence", "logs"):
        (output / folder).mkdir()
    for lang in LANGUAGES:
        (output / "images" / lang).mkdir()
    (output / "cases/manifest.json").write_text(
        json.dumps(dict(schema=1, cases=cases), indent=2) + "\n")
    jobs = {lang: [] for lang in LANGUAGES}
    all_jobs = []
    for case in cases:
        name = case["id"]
        raw = bytes.fromhex(case["hex"])
        base = case["base"]
        if base < 0 or base + len(raw) > 0x2000:
            raise ValueError("fixture outside supported image range")
        (output / "cases" / (name + ".bin")).write_bytes(raw)
        # Raw loader uses address zero; preserve original fixture addresses.
        image = bytearray(0x2002)
        image[base:base+len(raw)] = raw
        entries = " ".join(hex(x) for x in case.get("entries", [base]))
        for lang in case["languages"]:
            filename = name + ".bin"
            (output / "images" / lang / filename).write_bytes(image)
            jobs[lang].append(f"{filename}\t{entries}\n")
            all_jobs.append(f"{name}\t{lang}\t{entries}\n")
    (output / "jobs.tsv").write_text("".join(all_jobs))
    for lang, rows in jobs.items():
        if not rows:
            raise ValueError(f"empty batch: {lang}")
        (output / f"jobs-{lang}.tsv").write_text("".join(rows))
    return {lang: len(rows) for lang, rows in jobs.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("mode", choices=("smoke", "full"))
    args = parser.parse_args()
    print(prepare(args.output, args.mode))
