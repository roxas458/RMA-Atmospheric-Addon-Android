#!/usr/bin/env python3
"""Read-only inventory of a locally supplied game and mod installation."""
import argparse
import collections
import json
from pathlib import Path
import struct

def pe_info(path):
    try:
        with path.open("rb") as f:
            if f.read(2) != b"MZ":
                return {"format": "not-pe"}
            f.seek(60)
            offset = struct.unpack("<I", f.read(4))[0]
            f.seek(offset)
            if f.read(4) != b"PE\x00\x00":
                return {"format": "invalid-pe"}
            machine = struct.unpack("<H", f.read(2))[0]
            return {"format": "PE", "machine": {0x14c: "x86", 0x8664: "x64", 0xaa64: "arm64"}.get(machine, hex(machine))}
    except (OSError, struct.error):
        return {"format": "unreadable"}

def audit(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Root must be an existing directory")
    files = sorted((p for p in root.rglob("*") if not p.is_symlink() and p.is_file()), key=lambda p: (p.as_posix().casefold(), p.as_posix()))
    report = {"file_count": len(files), "archives": [], "windows_binaries": [], "lua_scripts": [], "shaders": [], "configs": [], "fsgame": [], "case_conflicts": [], "warnings": []}
    counts = collections.Counter()
    paths = collections.defaultdict(list)
    for p in files:
        rel = p.relative_to(root).as_posix()
        paths[rel.casefold()].append(rel)
        name = p.name.lower()
        ext = p.suffix.lower()
        counts[ext or "(none)"] += 1
        if name.startswith("gamedata.db"):
            report["archives"].append(rel)
        if ext in (".dll", ".exe"):
            report["windows_binaries"].append({"path": rel, **pe_info(p)})
        if ext in (".script", ".lua"):
            report["lua_scripts"].append(rel)
        if "shaders" in rel.lower().split("/"):
            report["shaders"].append(rel)
        if ext in (".ltx", ".xml"):
            report["configs"].append(rel)
        if name == "fsgame.ltx":
            report["fsgame"].append(rel)
    report["extensions"] = dict(sorted(counts.items()))
    report["case_conflicts"] = [v for v in paths.values() if len(v) > 1]
    if not report["archives"]:
        report["warnings"].append("No base archives detected. A mod-only folder is not a complete installation.")
    if not report["lua_scripts"]:
        report["warnings"].append("No loose Lua scripts found; they may be in archives.")
    if report["windows_binaries"]:
        report["warnings"].append("Windows binaries cannot be loaded by the native Android runtime.")
    if report["case_conflicts"]:
        report["warnings"].append("Case conflicts must be resolved before mounting on Android.")
    report["limitations"] = ["Inventory only; does not unpack archives, verify versions or establish runtime compatibility."]
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("rma-audit.json"))
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("Root must be an existing directory")
    report = audit(args.root)
    # Exclusive creation avoids replacing existing data accidentally.
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Files: {}; archives: {}; report: {}".format(report["file_count"], len(report["archives"]), args.output))

if __name__ == "__main__":
    main()
