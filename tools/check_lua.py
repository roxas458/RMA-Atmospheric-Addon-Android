#!/usr/bin/env python3
"""Syntax-only check of loose RMA scripts using a locally installed LuaJIT."""
import argparse
import json
import os
from pathlib import Path
import subprocess

CHECK = 'local f,e=loadfile(os.getenv("RMA_CHECK_FILE")); if not f then io.stderr:write(tostring(e)); os.exit(1) end'

def scan(root, exe):
    results = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in (".script", ".lua"):
            continue
        env = dict(os.environ)
        for k in ("LUA_INIT", "LUA_INIT_5_1", "LUA_PATH", "LUA_CPATH"):
            env.pop(k, None)
        env["RMA_CHECK_FILE"] = str(path.resolve())
        try:
            proc = subprocess.run([exe, "-e", CHECK], env=env, capture_output=True,
                                  text=True, errors="replace", timeout=15)
            results.append({"path": path.relative_to(root).as_posix(), "ok": proc.returncode == 0,
                            "diagnostic": proc.stderr.strip()[:4000]})
        except subprocess.TimeoutExpired:
            results.append({"path": path.relative_to(root).as_posix(), "ok": False, "diagnostic": "timeout"})
    return results

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gamedata", type=Path)
    p.add_argument("--luajit", default="luajit")
    args = p.parse_args()
    if not args.gamedata.is_dir():
        p.error("gamedata must be an existing directory")
    try:
        results = scan(args.gamedata, args.luajit)
    except OSError as exc:
        p.exit(2, str(exc) + "\n")
    print(json.dumps({"checked": len(results), "results": results,
                      "scope": "syntax only; no script execution or engine API checks"}, ensure_ascii=False, indent=2))
    return int(not results or any(not item["ok"] for item in results))

if __name__ == "__main__":
    raise SystemExit(main())
