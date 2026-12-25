#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/.." && pwd)
W=$(realpath "$1")
mapfile -t installed < <(find "$GHIDRA_INSTALL_DIR/Ghidra/Extensions" -name fr81.sla)
[[ ${#installed[@]} == 1 ]]
sla=${installed[0]}
tmp=$(mktemp -d)
cp "$sla" "$tmp/original.sla"
trap 'cp "$tmp/original.sla" "$sla"; rm -rf "$tmp"' EXIT
cp -R "$ROOT/data/languages" "$tmp/languages"
for mutation in mnemonic operands; do
    cp "$ROOT/data/languages/fr81ext.sinc" "$tmp/languages/fr81ext.sinc"
    python3 - "$tmp/languages/fr81ext.sinc" "$mutation" <<'PY'
import sys
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text()
pairs = [(":FADDs ",":TEMPADD "),(":FSUBs ",":FADDs "),(":TEMPADD ",":FSUBs ")] if sys.argv[2]=="mnemonic" else [(":FDIVs frk, frj, fri is",":FDIVs frj, frk, fri is")]
for old,new in pairs:
    assert s.count(old)==1, old
    s=s.replace(old,new)
p.write_text(s)
PY
    rm -f "$tmp/languages/fr81.sla"
    bash "$GHIDRA_INSTALL_DIR/support/sleigh" "$tmp/languages/fr81.slaspec"
    cp "$tmp/languages/fr81.sla" "$sla"
    bash "$HERE/ghidra-slots.sh" fr81:BE:16:default "$W/first.bin" 6 "$W/mutation-$mutation.txt"
    python3 - "$HERE" "$W" "$mutation" <<'PY'
import sys,gzip,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from golden_decode import compare,validate
here,w=map(Path,sys.argv[1:3])
name=sys.argv[3]
m=json.loads((here/"golden_decode_manifest.json").read_text())
sha=m["decodes"]["fr81-first"]
old=gzip.decompress((here/"baseline/fr81-first.txt.gz").read_bytes())
new=(w/("mutation-"+name+".txt")).read_bytes()
assert compare(old,196608,sha)
assert not compare(new,196608,sha), "mutation escaped golden gate"
changes=[(a,b) for a,b in zip(validate(old,196608),validate(new,196608)) if a!=b]
assert changes
for a,b in changes:
    if name=="mnemonic":
        assert (b"FADDs" in a and a.replace(b"FADDs",b"FSUBs")==b) or (b"FSUBs" in a and a.replace(b"FSUBs",b"FADDs")==b), (a,b)
    else:
        assert b"FDIVs" in a and b"FDIVs" in b, (a,b)
(w/("mutation-"+name+".json")).write_text(json.dumps({"mutation":name,"changed_slots":len(changes),"golden_rejected":True},indent=2))
print(name,len(changes),"golden rejected")
PY
done
