#!/usr/bin/env python3
"""Read-only preflight for an independently acquired OpenXRay Android checkout."""
import argparse
import json
from pathlib import Path
import subprocess

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

def inspect(root):
    root = root.resolve()
    commit = git(root, "rev-parse", "HEAD")
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Specify the upstream repository root")
    submodules = git(root, "submodule", "status", "--recursive").splitlines()
    required = ["CMakeLists.txt", "android", "src", "License.txt", "Externals/LuaJIT"]
    missing = [p for p in required if not (root / p).exists()]
    return {"revision": commit, "remote": git(root, "remote", "get-url", "origin"),
            "dirty": bool(git(root, "status", "--porcelain")),
            "submodules": submodules,
            "unready_submodules": [s for s in submodules if s[:1] in ("-", "+", "U")],
            "missing": missing,
            "licenses": [p for p in ("LICENSE", "License.txt") if (root / p).is_file()]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.checkout)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json.dumps(result, indent=2))
    return int(bool(result["missing"] or result["unready_submodules"] or result["dirty"]))

if __name__ == "__main__":
    raise SystemExit(main())
