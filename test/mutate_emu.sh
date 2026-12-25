#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/.." && pwd)
W=$(realpath "${1:?decode results directory}")
E="$W/emulator"
tmp=$(mktemp -d)
sla=
restore() {
    if [[ -n "$sla" ]]; then
        cp "$tmp/original.sla" "$sla" || return 1
        cmp "$tmp/original.sla" "$sla" || return 1
    fi
}
cleanup() { restore && rm -rf "$tmp"; }
trap cleanup EXIT
cp -R "$ROOT/data/languages" "$tmp/languages"
python3 - "$tmp/languages/fr60.sinc" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
old=":ADD rj, ri is op8=0xa6 & rj & ri {\n    local res:4 = ri + rj;"
assert s.count(old)==1
p.write_text(s.replace(old,old.replace("ri + rj","ri - rj")))
PY
for lang in fr81 fr60; do
    mapfile -t installed < <(find "$GHIDRA_INSTALL_DIR/Ghidra/Extensions" -name "$lang.sla")
    [[ ${#installed[@]} == 1 ]]
    cp "${installed[0]}" "$tmp/original.sla"
    sla=${installed[0]}
    sha256sum "$sla" > "$E/$lang-original-sla.sha256"
    rm -f "$tmp/languages/$lang.sla"
    bash "$GHIDRA_INSTALL_DIR/support/sleigh" "$tmp/languages/$lang.slaspec"
    cp "$tmp/languages/$lang.sla" "$sla"
    bash "$HERE/ghidra-slots.sh" "$lang:BE:16:default" "$W/first.bin" 6 "$E/$lang-semantic-decode.txt"
    python3 - "$HERE" "$E" "$lang" <<'PY'
import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from golden_decode import compare
here,e=map(Path,sys.argv[1:3])
lang=sys.argv[3]
m=json.loads((here/"golden_decode_manifest.json").read_text())
assert compare((e/(lang+"-semantic-decode.txt")).read_bytes(),m["corpora"]["first"][1],m["decodes"][lang+"-first"])
print(lang,"semantic mutation decode unchanged")
PY
    rm "$E/$lang-semantic-decode.txt"
    result="$E/$lang-semantic-mutation.txt"
    rm -f "$result"
    timeout 180 bash "$HERE/ghidra-script.sh" raw "$lang:BE:16:default" "$E/positive/emu.bin" EmuCheck.java "$E/positive/emu.txt" "$result"
    cat "$result"
    if python3 "$HERE/strict_emu.py" "$result"; then
        echo "Semantic mutation escaped gate" >&2
        exit 1
    fi
    python3 - "$HERE" "$result" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from emu_tests import TESTS
expected=["FAIL add: R0=fffffffe (want c)"]+["PASS "+t[0] for t in TESTS[1:]]+["emulator tests: 8 passed, 1 failed"]
assert Path(sys.argv[2]).read_text().splitlines()==expected
PY
    restore
    sha256sum -c "$E/$lang-original-sla.sha256"
    sla=
    timeout 180 bash "$HERE/ghidra-script.sh" raw "$lang:BE:16:default" "$E/positive/emu.bin" EmuCheck.java "$E/positive/emu.txt" "$E/$lang-restored.txt"
    python3 "$HERE/strict_emu.py" "$E/$lang-restored.txt"
    echo "$lang semantic mutation rejected; original SLA restored and verified"
done
