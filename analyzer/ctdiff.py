#!/usr/bin/env python3
"""Compare two extracted CoreTrust files without normalizing instruction values."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

PATTERN = re.compile(rb"[ -~]{5,}")

def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def printable(p: Path) -> set[str]:
    return {m.group().decode("ascii", "replace") for m in PATTERN.finditer(p.read_bytes())}

def compare(old: Path, new: Path) -> dict:
    if not old.is_file() or not new.is_file():
        raise FileNotFoundError("Both inputs must be files")
    old_hash, new_hash = digest(old), digest(new)
    a, b = printable(old), printable(new)
    return {
        "old": {"path": str(old), "size": old.stat().st_size, "sha256": old_hash},
        "new": {"path": str(new), "size": new.stat().st_size, "sha256": new_hash},
        "identical": old_hash == new_hash,
        "strings_added": sorted(b - a),
        "strings_removed": sorted(a - b),
        "interpretation": "Byte-identical" if old_hash == new_hash else
            "Files differ; inspect Mach-O metadata and ARM64 functions before drawing conclusions.",
        "limitations": [
            "Printable-string comparison is not a code diff.",
            "No instruction operands are normalized or discarded because this tool does not disassemble.",
            "A binary difference does not prove a vulnerability."
        ]
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("old", type=Path)
    p.add_argument("new", type=Path)
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    result = compare(a.old, a.new)
    output = json.dumps(result, indent=2)
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(output + "\n", encoding="utf-8")
    print(output)

if __name__ == "__main__":
    main()
