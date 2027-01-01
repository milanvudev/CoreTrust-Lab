#!/usr/bin/env python3
"""Create a provenance-first inventory of extracted CoreTrust-related files."""
import hashlib, json, pathlib, re, sys
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "extracted")
out=pathlib.Path(sys.argv[2] if len(sys.argv)>2 else "report/coretrust-inventory.json")
magic={bytes.fromhex("feedfacf"):"Mach-O 64",bytes.fromhex("cffaedfe"):"Mach-O 64 swapped",bytes.fromhex("feedface"):"Mach-O 32",bytes.fromhex("cefaedfe"):"Mach-O 32 swapped",bytes.fromhex("cafebabe"):"FAT Mach-O"}
pat=re.compile(rb"[ -~]{5,}")
terms=("cms","signer","certificate","trust","cdhash","entitlement","signature","provision","chain","coretrust")
items=[]
for p in sorted(root.rglob("*")):
    if not p.is_file(): continue
    h=hashlib.sha256(); strings=[]
    with p.open("rb") as f:
        head=f.read(4); h.update(head)
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
            strings.extend(x.decode("ascii","replace") for x in pat.findall(block))
    hits=sorted({s for s in strings if any(t in s.lower() for t in terms)})
    items.append({"path":str(p),"size":p.stat().st_size,"sha256":h.hexdigest(),
                  "magic":head.hex(),"format":magic.get(head,"unknown"),
                  "keyword_strings":hits[:300]})
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({"scope":"static inventory only; not a vulnerability verdict","files":items},indent=2)+"\n")
print(f"Inventoried {len(items)} files; report: {out}")
if not items: sys.exit("No matching files extracted")
