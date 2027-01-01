#!/usr/bin/env python3
"""Inventory an extracted CoreTrust binary; static triage only."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

MAGIC = {
    bytes.fromhex("feedface"): "Mach-O 32-bit big-endian",
    bytes.fromhex("cefaedfe"): "Mach-O 32-bit little-endian",
    bytes.fromhex("feedfacf"): "Mach-O 64-bit big-endian",
    bytes.fromhex("cffaedfe"): "Mach-O 64-bit little-endian",
    bytes.fromhex("cafebabe"): "Mach-O universal/fat",
}
STRINGS = re.compile(rb"[ -~]{5,}")
KEYWORDS = ("coretrust", "cms", "signer", "certificate", "trust", "cdhash",
            "entitlement", "signature", "oid", "provision", "chain")

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def inspect(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(path)
    data = path.read_bytes()
    strings = [m.group().decode("ascii", "replace") for m in STRINGS.finditer(data)]
    hits = [{"value": s, "keywords": [k for k in KEYWORDS if k in s.lower()]}
            for s in strings if any(k in s.lower() for k in KEYWORDS)]
    return {
        "path": str(path), "size": len(data), "sha256": sha256(path),
        "magic": data[:4].hex(), "format_guess": MAGIC.get(data[:4], "unknown"),
        "printable_string_count": len(strings), "keyword_hits": hits,
        "limitations": [
            "String matches do not establish reachability or security impact.",
            "This inventory does not decrypt containers or unpack compressed kernelcaches.",
            "Use a validated Mach-O parser and ARM64 disassembler for function-level review."
        ]
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary", type=Path)
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    result = inspect(a.binary)
    output = json.dumps(result, indent=2)
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(output + "\n", encoding="utf-8")
    print(output)

if __name__ == "__main__":
    main()
