#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
: "${GHIDRA_INSTALL_DIR:?set GHIDRA_INSTALL_DIR}" "${SLOTDIS:?set SLOTDIS}"
mkdir -p "${1:?output directory}"
W=$(cd "$1" && pwd)
python3 "$HERE/gen_corpus.py" "$W" 1
(cd "$W" && sha256sum first.bin fuzz.bin > corpus.sha256)
status=0
for corpus in first fuzz; do
    "$SLOTDIS" fr30 6 "$W/$corpus.bin" -e big > "$W/$corpus.ref"
    for lang in fr81 fr60; do
        bash "$HERE/ghidra-slots.sh" "$lang:BE:16:default" "$W/$corpus.bin" 6 "$W/$lang-$corpus.txt"
        python3 "$HERE/compare.py" "$W/$lang-$corpus.txt" "$W/$corpus.ref" > "$W/$lang-$corpus.cmp"
        python3 "$HERE/strict_decode.py" "$lang" "$corpus" "$W/$lang-$corpus.txt" "$W/$corpus.ref" --binary "$W/$corpus.bin" --details "$W/$lang-$corpus.details.jsonl" > "$W/$lang-$corpus.json" || status=1
        cat "$W/$lang-$corpus.json"
    done
done
# Diagnostic corpus is deliberately separate from the upstream baseline.
python3 "$HERE/gen_fldm_corpus.py" "$W/fldm.bin"
bash "$HERE/ghidra-slots.sh" "fr81:BE:16:default" "$W/fldm.bin" 6 "$W/fr81-fldm.txt"
(cd "$W" && sha256sum fldm.bin >> corpus.sha256)
python3 "$HERE/constructor_coverage.py" "$W" || status=1
python3 "$HERE/golden_decode.py" "$W" || status=1
exit "$status"
