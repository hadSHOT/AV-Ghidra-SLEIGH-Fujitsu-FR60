"""Import only the previously approved decode output, never update hashes."""
import argparse
import gzip
import json
from pathlib import Path
from zipfile import ZipFile
from golden_decode import digest, validate

def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    a = p.parse_args()
    here = Path(__file__).resolve().parent
    manifest = json.loads((here/"golden_decode_manifest.json").read_text())
    outputs = {}
    with ZipFile(a.archive) as z:
        for corpus,(sha,count) in manifest["corpora"].items():
            data = z.read(corpus+".bin")
            if len(data)!=count*6 or digest(data)!=sha:
                raise ValueError("unapproved corpus: "+corpus)
        for name,sha in manifest["decodes"].items():
            data = z.read(name+".txt")
            validate(data,manifest["corpora"][name.split("-",1)[1]][1])
            if digest(data)!=sha:
                raise ValueError("unapproved decode: "+name)
            outputs[name] = gzip.compress(data,compresslevel=9,mtime=0)
    target = here/"baseline"
    target.mkdir(exist_ok=True)
    for name,data in outputs.items():
        (target/(name+".txt.gz")).write_bytes(data)
        print(name,len(data))
if __name__=="__main__":
    main()
