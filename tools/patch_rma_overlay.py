#!/usr/bin/env python3
"""Apply a small, revision-specific RMA Android overlay patch in a local checkout."""
import argparse
from pathlib import Path
import subprocess

REVISION = "1b84cfbc5efa3e9af942164e5a3c2dde43b77f51"
ACTIVITY = Path("android/app/src/main/java/org/openxray/OpenXRayActivity.java")
EDITS = [
  [
    "                patchGameMode(dir, gameMode);",
    "                if (!\"soc\".equals(gameMode)) patchGameMode(dir, gameMode);"
  ],
  [
    "            verifyOverlayScripts(dir, gameMode, resBase);",
    "            if (!\"soc\".equals(gameMode)) verifyOverlayScripts(dir, gameMode, resBase);"
  ],
  [
    "                byte[] current = readFile(targetFsgame);",
    "                byte[] current = readFile(targetFsgame);\n                if (current == null) {\n                    AppLog.w(\"FileSystem\", \"Cannot read existing fsgame.ltx; preserving it.\");\n                    return;\n                }\n                if (\"soc\".equals(resBase)) bundled = mergeRmaArchiveAliases(current, bundled);"
  ],
  [
    "    private static byte[] readAll(java.io.InputStream in) throws java.io.IOException {",
    "    // RMA: preserve original bytes and custom aliases; append only missing archive paths.\n    static byte[] mergeRmaArchiveAliases(byte[] current, byte[] bundled) {\n        java.nio.charset.Charset charset = java.nio.charset.StandardCharsets.ISO_8859_1;\n        String original = new String(current, charset);\n        java.util.Set<String> keys = new java.util.HashSet<>();\n        for (String line : original.split(\"\\\\r?\\\\n\")) {\n            int eq = line.indexOf('=');\n            if (eq > 0) keys.add(line.substring(0, eq).trim().toLowerCase(java.util.Locale.ROOT));\n        }\n        StringBuilder extra = new StringBuilder();\n        for (String line : new String(bundled, charset).split(\"\\\\r?\\\\n\")) {\n            int eq = line.indexOf('=');\n            if (eq <= 0) continue;\n            String key = line.substring(0, eq).trim().toLowerCase(java.util.Locale.ROOT);\n            if ((key.startsWith(\"$arch_dir\") || key.equals(\"$game_arch_mp$\")) && keys.add(key)) {\n                extra.append(line).append('\\n');\n            }\n        }\n        if (extra.length() == 0) return current;\n        return (original + \"\\n; RMA Android archive mounts\\n\" + extra).getBytes(charset);\n    }\n\n    private static byte[] readAll(java.io.InputStream in) throws java.io.IOException {"
  ],
  [
    "    private void extractAssetFolder(String assetPath, File targetDir) {",
    "    private void extractAssetFolder(String assetPath, File targetDir) {\n        if (assetPath.startsWith(\"soc/gamedata\")) {\n            extractRmaMissingAssets(assetPath, targetDir);\n            return;\n        }"
  ],
  [
    "    private void extractAssetFolder(String assetPath, File targetDir) {",
    "    // RMA: never overwrite existing loose files, including case-only matches.\n    private void extractRmaMissingAssets(String assetPath, File target) {\n        try {\n            File parent = target.getParentFile();\n            if (parent == null || !parent.isDirectory()) return;\n            File[] siblings = parent.listFiles();\n            if (siblings == null) return;\n            for (File sibling : siblings) {\n                if (sibling.getName().equalsIgnoreCase(target.getName())\n                        && !sibling.getName().equals(target.getName())) {\n                    AppLog.w(\"FileSystem\", \"RMA case conflict, preserving: \" + sibling.getName());\n                    return;\n                }\n            }\n            String[] children = getAssets().list(assetPath);\n            if (children != null && children.length > 0) {\n                if (!target.isDirectory() && !target.mkdir()) return;\n                for (String child : children)\n                    extractRmaMissingAssets(assetPath + \"/\" + child, new File(target, child));\n                return;\n            }\n            if (target.exists()) return;\n            try (java.io.InputStream in = getAssets().open(assetPath)) {\n                if (!target.createNewFile()) return;\n                boolean complete = false;\n                try (java.io.OutputStream out = new java.io.FileOutputStream(target)) {\n                    byte[] buffer = new byte[8192];\n                    int n;\n                    while ((n = in.read(buffer)) != -1) out.write(buffer, 0, n);\n                    complete = true;\n                } finally {\n                    if (!complete) target.delete();\n                }\n            }\n        } catch (Exception e) {\n            AppLog.e(\"FileSystem\", \"RMA missing asset extraction failed: \" + assetPath, e);\n        }\n    }\n\n    private void extractAssetFolder(String assetPath, File targetDir) {"
  ]
]

def transform(text):
    for old, new in EDITS:
        if text.count(old) != 1:
            raise ValueError("Upstream changed or already patched: " + old[:100])
        text = text.replace(old, new, 1)
    return text

def apply(root):
    root = Path(root).resolve()
    head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if head != REVISION:
        raise ValueError("Unexpected upstream revision: " + head)
    lua = root / "Externals/LuaJIT-proj/CMakeLists.txt"
    old_lua = lua.read_text(encoding="utf-8")
    anchor = 'if ((ANDROID AND WIN32) OR (ANDROID AND EXISTS "${CMAKE_SOURCE_DIR}/android/minilua.exe"))'
    if old_lua.count(anchor) != 1:
        raise ValueError("Unexpected LuaJIT host tools configuration")
    new_lua = old_lua.replace(anchor, "if (ANDROID AND CMAKE_HOST_WIN32)", 1)
    path = root / ACTIVITY
    dirty = subprocess.check_output(["git", "-C", str(root), "status", "--porcelain", "--", str(ACTIVITY), str(lua.relative_to(root))], text=True)
    if dirty:
        raise ValueError("Activity already modified; use a clean checkout")
    original = path.read_text(encoding="utf-8")
    updated = transform(original)
    path.write_text(updated, encoding="utf-8")
    lua.write_text(new_lua, encoding="utf-8")
    return path

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkout", type=Path)
    print(apply(p.parse_args().checkout))
