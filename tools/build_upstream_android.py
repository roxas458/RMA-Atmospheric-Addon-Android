#!/usr/bin/env python3
"""Build a pinned upstream Android baseline in a separate, local checkout."""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import zipfile

UPSTREAM = "https://github.com/Eternal-Entropia/openxray-android.git"
REVISION = "1b84cfbc5efa3e9af942164e5a3c2dde43b77f51"
GAMESPY_BASE = "3e434803d95c206c065c6172536b45c357bf3e21"
# OpenXRay/GameSpy PR #8, original upstream authorship retained.
GAMESPY_ANDROID_FIX = "eb1e41cafc89e31e55df40d499d38a06557e5c04"
REQUIRED = {"libxrCore.so", "libxrGame.so", "libxrEngine.so", "libxrAPI.so", "libc++_shared.so", "libxrLuaJIT.so", "libxrLuabind.so", "libSDL2.so", "libopenal.so", "libmain.so", "libxrRender_GL.so"}

def run(args, cwd, capture=False):
    return subprocess.run([str(x) for x in args], cwd=cwd, check=True,
                          text=True, stdout=subprocess.PIPE if capture else None).stdout

def git(root, *args):
    return run(["git", *args], root, True).strip()

def prepare(root):
    root = root.resolve()
    if not root.exists():
        root.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--no-checkout", UPSTREAM, root], root.parent)
        git(root, "checkout", "--detach", REVISION)
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Not a standalone upstream checkout")
    if git(root, "rev-parse", "HEAD") != REVISION:
        raise ValueError("Upstream revision differs; refusing to reset local changes")
    if git(root, "status", "--porcelain"):
        raise ValueError("Upstream checkout is dirty")
    run(["git", "submodule", "update", "--init", "--recursive"], root)
    if any(line.startswith(("-", "+", "U")) for line in git(root, "submodule", "status", "--recursive").splitlines()):
        raise ValueError("Submodule checkout is not pinned")
    for path in ("LICENSE", "License.txt", "android/app/build.gradle", "src/xrCore", "src/xrGame", "Externals/LuaJIT", "Externals/luabind"):
        if not (root / path).exists():
            raise ValueError("Required upstream component missing: " + path)
    return root

def update_gamespy_for_android(root):
    sub = root / "Externals/GameSpy"
    if git(sub, "rev-parse", "HEAD") != GAMESPY_BASE:
        raise ValueError("Unexpected original GameSpy revision")
    if git(sub, "status", "--porcelain"):
        raise ValueError("GameSpy checkout is dirty")
    run(["git", "fetch", "--no-tags", "https://github.com/OpenXRay/GameSpy.git", GAMESPY_ANDROID_FIX], sub)
    git(sub, "checkout", "--detach", GAMESPY_ANDROID_FIX)
    if git(sub, "rev-parse", "HEAD") != GAMESPY_ANDROID_FIX:
        raise ValueError("Could not pin GameSpy Android fix")
    print("GameSpy Android fix:", GAMESPY_ANDROID_FIX, flush=True)

def inspect_apk(apk):
    with zipfile.ZipFile(apk) as z:
        names = z.namelist()
        libs = {n.rsplit("/", 1)[-1]: n for n in names
                if n.startswith("lib/arm64-v8a/") and n.endswith(".so")}
        missing = sorted(REQUIRED - libs.keys())
        wrong = []
        for n in libs.values():
            with z.open(n) as f:
                h = f.read(20)
            if (len(h) < 20 or h[:4] != b"\x7fELF" or h[4:6] != b"\x02\x01"
                    or struct.unpack_from("<H", h, 18)[0] != 183):
                wrong.append(n)
        other_abis = sorted({n.split("/")[1] for n in names
                             if n.startswith("lib/") and n.endswith(".so")
                             and not n.startswith("lib/arm64-v8a/")})
    return {"apk": str(apk), "arm64_libraries": sorted(libs), "missing_expected": missing,
            "invalid_elf": wrong, "other_abis": other_abis,
            "passed": bool(libs) and not (missing or wrong or other_abis)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkout", type=Path, help="Separate local upstream checkout")
    p.add_argument("--build", action="store_true", help="Build upstream debug APK, not a RMA release")
    p.add_argument("--rma-overlay", action="store_true", help="Apply experimental SoC resource preservation and host-build patch")
    p.add_argument("--reviewed-terms", action="store_true", help="Confirm local use complies with upstream and GSC terms")
    args = p.parse_args()
    if not args.reviewed_terms:
        p.error("Review upstream LICENSE, License.txt and GSC terms before acquiring/building")
    try:
        root = prepare(args.checkout)
        print("Prepared pinned upstream:", REVISION, flush=True)
        if args.rma_overlay:
            if __package__:
                from .patch_rma_overlay import apply as apply_overlay
            else:
                from patch_rma_overlay import apply as apply_overlay
            print("Patched:", apply_overlay(root), flush=True)
            update_gamespy_for_android(root)
        if args.build:
            android = root / "android"
            cmd = ["cmd", "/c", "gradlew.bat"] if os.name == "nt" else ["bash", "./gradlew"]
            run(cmd + [":app:assembleDebug", "--no-daemon", "--max-workers=2"], android)
            apks = sorted((android / "app/build/outputs/apk/debug").glob("*.apk"))
            if len(apks) != 1:
                raise ValueError("Expected one debug APK, found " + str(len(apks)))
            report = inspect_apk(apks[0])
            print(json.dumps(report, indent=2))
            return 0 if report["passed"] else 1
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        p.exit(1, str(exc) + "\n")

if __name__ == "__main__":
    raise SystemExit(main())
