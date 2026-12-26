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
for mutation in mnemonic operands fldm shared; do
    lang=fr81; corpus=first
    [[ $mutation != fldm ]] || corpus=fldm
    [[ $mutation != shared ]] || lang=fr60
    mapfile -t installed < <(find "$GHIDRA_INSTALL_DIR/Ghidra/Extensions" -name "$lang.sla")
    [[ ${#installed[@]} == 1 ]]
    sla=${installed[0]}
    cp "$sla" "$tmp/original.sla"
    cp "$ROOT/data/languages/fr60.sinc" "$tmp/languages/fr60.sinc"
    cp "$ROOT/data/languages/fr81ext.sinc" "$tmp/languages/fr81ext.sinc"
    source=fr81ext.sinc
    [[ $mutation != shared ]] || source=fr60.sinc
    python3 - "$tmp/languages/$source" "$mutation" <<'PY'
import sys
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text()
pairs = [(":FADDs ",":TEMPADD "),(":FSUBs ",":FADDs "),(":TEMPADD ",":FSUBs ")] if sys.argv[2]=="mnemonic" else [(":FDIVs frk, frj, fri is",":FDIVs frj, frk, fri is")]
if sys.argv[2]=="fldm":
    pairs=[("fldm_fr13:\tFR13\t", "fldm_fr13:\tFR12\t"), ("is FR13 & fldm_fr14 & fldm13=1 & fldm14=0", "is FR12 & fldm_fr14 & fldm13=1 & fldm14=0")]
elif sys.argv[2]=="shared":
    pairs=[(":ADD rj, ri is op8=0xa6",":ADDMUT rj, ri is op8=0xa6")]
for old,new in pairs:
    assert s.count(old)==1, old
    s=s.replace(old,new)
p.write_text(s)
PY
    rm -f "$tmp/languages/$lang.sla"
    bash "$GHIDRA_INSTALL_DIR/support/sleigh" "$tmp/languages/$lang.slaspec"
    cp "$tmp/languages/$lang.sla" "$sla"
    bash "$HERE/ghidra-slots.sh" "$lang:BE:16:default" "$W/$corpus.bin" 6 "$W/mutation-$mutation.txt"
    python3 - "$HERE" "$W" "$mutation" "$lang" "$corpus" <<'PY'
import sys,gzip,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from golden_decode import compare,validate
here,w=map(Path,sys.argv[1:3])
name=sys.argv[3]
m=json.loads((here/"golden_decode_manifest.json").read_text())
key=sys.argv[4]+"-"+sys.argv[5]
count=m["corpora"][sys.argv[5]][1]
sha=m["decodes"][key]
old=gzip.decompress((here/"baseline"/(key+".txt.gz")).read_bytes())
new=(w/("mutation-"+name+".txt")).read_bytes()
assert compare(old,count,sha)
assert not compare(new,count,sha), "mutation escaped golden gate"
changes=[(a,b) for a,b in zip(validate(old,count),validate(new,count)) if a!=b]
assert changes
for a,b in changes:
    if name=="mnemonic":
        assert (b"FADDs" in a and a.replace(b"FADDs",b"FSUBs")==b) or (b"FSUBs" in a and a.replace(b"FSUBs",b"FADDs")==b), (a,b)
    elif name=="operands":
        prefix, operands=a.split(b"FDIVs",1)
        parts=operands.strip().split(b",")
        assert len(parts)==3
        assert b.split(b"FDIVs",1)[0]==prefix
        assert b.split(b"FDIVs",1)[1].replace(b" ",b"").split(b",")==[parts[1].strip(),parts[0].strip(),parts[2].strip()], (a,b)
    elif name=="fldm":
        assert b"FLDM" in a and a.replace(b"FR13",b"FR12")==b, (a,b)
    else:
        assert b"ADD" in a and a.replace(b"ADD",b"ADDMUT")==b, (a,b)
(w/("mutation-"+name+".json")).write_text(json.dumps({"mutation":name,"changed_slots":len(changes),"golden_rejected":True},indent=2))
print(name,len(changes),"golden rejected")
PY
    cp "$tmp/original.sla" "$sla"
done
