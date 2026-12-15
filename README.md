# RMA Atmospheric Addon — Android

Unofficial native Android adaptation of R.M.A. Atmospheric Addon 3.0.2 for S.T.A.L.K.E.R.: Shadow of Chernobyl 1.0006.

**Status: 0.3.1 experimental build preparation (partial). Not a playable port or APK.**

Target: ARM64 Android, native X-Ray runtime, mobile input and local game data. No Windows emulator is planned.

## Implemented

- Revision-specific patch for the actual upstream Android activity: preserve existing SoC loose assets, skip retired-script cleanup, append missing archive aliases to fsgame.ltx.
- Linux LuaJIT host-generator selection fix; manual ARM64 Android build workflow with regression tests and APK inspection.

- Pinned upstream Android engine preparation and explicit Gradle debug build command; ARM64 ELF inspection of resulting APK.
- LuaJIT syntax-only audit of local loose scripts; synthetic APK inspection tests.

- C++17 resource index with loose mod overlay precedence, ASCII case handling and archive discovery.
- CMake host and Android ARM64 build configuration for the resource index.
- Read-only upstream checkout preflight and synthetic regression tests.
- Python installation inventory for Windows libraries, scripts and configuration files.

See [native build instructions](docs/NATIVE_BUILD.md) and [upstream integration](docs/UPSTREAM.md). See [engine baseline](docs/ENGINE_BASELINE.md) for the actual upstream build path. Source is prepared in a separate local checkout, not vendored here. The full engine and dependencies have not been built or linked in this repository; actual RMA archive decoding, LTX compatibility and gameplay remain unvalidated. No Android APK has been produced or validated. See [RMA overlay and build](docs/OVERLAY.md); the [manual workflow](https://github.com/roxas458/RMA-Atmospheric-Addon-Android/actions/workflows/android-arm64.yml) requires review and confirmation of applicable terms. Do not install over an existing upstream app or use valuable saves.

## Local validation

With Python 3.8+ and a legally obtained game installation with RMA 3.0.2 installed:

```powershell
python tools/audit_rma.py "C:\\Games\\RMA" -o rma-audit.json
python -m unittest discover -s tests -v
```

Keep reports and commercial assets local. See the native build instructions for CMake and CTest commands.

## Roadmap

- 0.3: run native build, resolve compile/link errors and validate archive mounting, script and configuration compatibility
- 0.4: graphics and shaders
- 0.5: mobile launcher and input
- 0.6: first experimental ARM64 APK after compilation succeeds

## Attribution

See [CREDITS.md](CREDITS.md) and [upstream integration](docs/UPSTREAM.md). Game and mod assets are not distributed. Original copyright and applicable licenses will be retained. No affiliation with GSC Game World or the original mod authors.
