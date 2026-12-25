import re
import struct
import sys
from pathlib import Path
from compare import sem_norm

NAMES = [f"{opt}_{name}.elf" for opt in ("O2", "Os")
         for name in ("lua", "zlib_example", "zlib_minigzip")]

def elf_header(data, kind=2):
    if len(data)<52 or data[:7]!=b"\x7fELF\x01\x02\x01" or struct.unpack_from(">HH",data,16)!=(kind,84):
        raise ValueError("expected big-endian ELF32 FR30")

def rows(path):
    result={}
    for line in path.read_text().splitlines():
        address,length,ins=line.split(maxsplit=2)
        address=int(address,16)
        length=int(length)
        if address in result or address%2 or length not in (2,4,6) or not ins:
            raise ValueError(f"invalid row: {line}")
        result[address]=(length,sem_norm(ins))
    if not result:
        raise ValueError("empty listing")
    return result

def validate_summary(s,count):
    if not re.search(r"^language: fr60:BE:16:default\s+compiler:",s,re.M):
        raise ValueError("unexpected language")
    def metric(name):
        m=re.search(r"^"+name+r": (\d+)",s,re.M)
        if not m:
            raise ValueError("missing "+name)
        return int(m[1])
    n=metric("functions")
    if n<=0 or metric("instructions")!=count or metric("bad-instruction bookmarks"):
        raise ValueError("invalid analysis counts")
    m=re.search(r"^decompile: (\d+) ok, (\d+) failed, (\d+) timed out \(of (\d+); (\d+) EXTERNAL-block stubs skipped\)$",s,re.M)
    if not m:
        raise ValueError("missing decompile summary")
    ok,fail,tmo,total,skip=map(int,m.groups())
    if not ok or fail or tmo or total!=n or ok+skip!=n:
        raise ValueError("incomplete or failed decompilation")
    return n

def run(samples,work):
    if sorted(p.name for p in samples.glob("*.elf"))!=sorted(NAMES):
        raise ValueError("incorrect ELF sample set")
    for name in ("zlib_inflate.o","zlib_deflate.o"):
        elf_header((samples/name).read_bytes(),1)
    for name in NAMES:
        elf_header((samples/name).read_bytes())
        g=rows(work/(name+".slots"))
        o=rows(work/(name+".ref"))
        if g.keys()!=o.keys():
            raise ValueError(name+": address mismatch")
        diff=[a for a in g if g[a]!=o[a]]
        n=validate_summary((work/(name+".sum")).read_text(),len(g))
        if not (work/(name+".c")).stat().st_size:
            raise ValueError("empty decompilation")
        print(name,n,"functions",len(g),"instructions",len(diff),"normalized differences",flush=True)
        if diff:
            raise ValueError(f"{name}: first mismatch at {diff[0]:x}")

if __name__=="__main__":
    try:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
    except (OSError,ValueError) as e:
        sys.exit(str(e))
