#!/usr/bin/env bash
# Usage: reproduce-delay-slot.sh NEW_OUTPUT_DIR [smoke|full]
# Default full preserves the historical coverage. Run smoke explicitly first.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
W=$(realpath -m "${1:?new output directory}")
MODE=${2:-full}
: "${GHIDRA_INSTALL_DIR:?set GHIDRA_INSTALL_DIR}"
case "$MODE" in
    smoke) DEFAULT_TIMEOUT=1800 ;;
    full) DEFAULT_TIMEOUT=7200 ;;
    *) echo "Expected smoke or full" >&2; exit 2 ;;
esac
TIMEOUT=${BATCH_TIMEOUT_SECONDS:-$DEFAULT_TIMEOUT}
if [[ ! $TIMEOUT =~ ^[1-9][0-9]*$ ]]; then
    echo "BATCH_TIMEOUT_SECONDS must be a positive integer" >&2
    exit 2
fi
# Refuse existing directories to avoid stale evidence.
mkdir "$W"
python3 "$HERE/prepare_delay_slot_batch.py" "$W" "$MODE"
PROJ=$(mktemp -d "${TMPDIR:-/tmp}/ds-batch.XXXXXX")
trap 'rm -rf "$PROJ"' EXIT
failures=0
printf 'language\texpected_programs\telapsed_seconds\theadless_exit\tscript_error\n' > "$W/batch-runs.tsv"
for lang in fr60 fr81; do
    count=$(wc -l < "$W/jobs-$lang.tsv")
    log="$W/logs/$lang.log"
    echo "Running $lang batch ($count isolated programs)"
    start=$SECONDS
    status=0
    timeout --kill-after=30s "$TIMEOUT" \
        "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" "$PROJ" "$lang" \
        -import "$W/images/$lang" -loader BinaryLoader \
        -processor "$lang:BE:16:default" -noanalysis \
        -scriptPath "$HERE" -postScript DelaySlotCheck.java batch \
        "$W/jobs-$lang.tsv" "$W/evidence" "$lang" \
        -deleteProject >"$log" 2>&1 || status=$?
    script_error=0
    if grep -qE 'SCRIPT ERROR|Exception' "$log"; then
        script_error=1
    fi
    printf '%s\t%s\t%s\t%s\t%s\n' "$lang" "$count" "$((SECONDS-start))" "$status" "$script_error" >> "$W/batch-runs.tsv"
    if (( status != 0 || script_error != 0 )); then
        echo "Headless batch failure: $lang (exit=$status, script_error=$script_error)" >&2
        failures=$((failures+1))
    fi
done
status=0
python3 "$HERE/strict_delay_slot.py" "$W/cases/manifest.json" \
    "$W/evidence" "$W/report.json" || status=$?
printf 'Mode: %s; JVM launches: 2; batch failures: %s; validator exit: %s\n' "$MODE" "$failures" "$status"
if (( failures != 0 || status != 0 )); then
    exit 1
fi
