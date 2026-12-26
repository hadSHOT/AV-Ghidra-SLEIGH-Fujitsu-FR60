#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
W=$(realpath -m "${1:?new output directory}")
: "${GHIDRA_INSTALL_DIR:?set GHIDRA_INSTALL_DIR}"
# Refuse existing directories to avoid stale evidence.
mkdir "$W"
mkdir "$W/evidence" "$W/logs" "$W/images"
python3 "$HERE/gen_delay_slot_cases.py" "$W/cases"
# Raw loader uses address zero. Pad each image to preserve fixture addresses.
# Map direct targets through 0x2000, with zero-filled trailing memory.
python3 - "$W" <<'PY'
import json
import sys
from pathlib import Path
w = Path(sys.argv[1])
cases = json.loads((w/"cases/manifest.json").read_text())["cases"]
with (w/"jobs.tsv").open("w") as jobs:
    for case in cases:
        raw = (w/"cases"/(case["id"]+".bin")).read_bytes()
        base = case["base"]
        if base < 0 or base + len(raw) > 0x2000:
            raise ValueError("fixture outside supported image range")
        image = bytearray(0x2002)
        image[base:base+len(raw)] = raw
        (w/"images"/(case["id"]+".bin")).write_bytes(image)
        entries = " ".join(hex(x) for x in case.get("entries", [base]))
        for lang in case["languages"]:
            jobs.write(f'{case["id"]}\t{lang}\t{entries}\n')
PY
failures=0
while IFS=$'\t' read -r id lang entries; do
    read -r -a addresses <<< "$entries"
    name="$id.$lang"
    echo "Running $name"
    if ! timeout 180 bash "$HERE/ghidra-script.sh" raw "$lang:BE:16:default" \
        "$W/images/$id.bin" DelaySlotCheck.java "$W/evidence/$name.tsv" \
        "${addresses[@]}" >"$W/logs/$name.log" 2>&1; then
        echo "Headless failure: $name" >&2
        failures=$((failures+1))
    fi
done < "$W/jobs.tsv"
status=0
python3 "$HERE/strict_delay_slot.py" "$W/cases/manifest.json" \
    "$W/evidence" "$W/report.json" || status=$?
printf 'Headless failures: %s; validator exit: %s\n' "$failures" "$status"
if (( failures != 0 || status != 0 )); then
    exit 1
fi
