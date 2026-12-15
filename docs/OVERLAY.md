# 0.3.1 — Experimental SoC overlay

The local patch targets the pinned upstream revision 1b84cfbc5efa3e9af942164e5a3c2dde43b77f51, not arbitrary releases. It modifies the real Android activity before Gradle invokes the native engine build.

- SoC extraction creates only missing loose files; existing files (including case-only name matches) remain untouched.
- SoC skips the upstream retired-script cleanup and forced rewrite of openxray.ltx.
- Existing fsgame.ltx is extended with missing archive aliases from the bundled SoC config; existing aliases and original byte encoding are preserved. The upstream backup mechanism retains an earlier copy. It does not repair conflicting aliases.
- Linux builds select host-native LuaJIT generator tools instead of bundled Windows executables.
- APK validation checks expected native libraries and AArch64 ELF headers; it does not prove runtime compatibility.

## Build
Review upstream LICENSE, License.txt, GSC EULA and guidelines and any relevant dependency and asset distribution terms first. Use a fresh separate checkout. The manual GitHub Actions workflow requires explicit confirmation of these terms and attempts the native debug build; it does not run on ordinary pushes.

Locally:
```sh
python tools/build_upstream_android.py ../openxray-android-rma --reviewed-terms --rma-overlay --build
```

This is an experimental upstream-based APK with an RMA preservation patch, not a validated port. Do not redistribute until license compliance (including third-party notices and bundled assets) is confirmed. No commercial game or mod assets are copied into our repository. The upstream application ID remains unchanged; avoid installing over an existing upstream installation. Use a disposable copy of legally acquired game and mod files. New bundled loose files may still shadow resources inside RMA archives; existing case-conflicting directories are skipped. Engine API compatibility, archive decoding, menu and campaign remain untested. Do not use valuable saves.

## Runtime validation
After a successful build, inspect Android logcat for native library loading, archive count, system.ltx and script errors; verify menu, then a new game. No successful Android build or device test is claimed.

## Build #2 hotfix

The ARM64 compiler stopped in GameSpy at pthread_cancel, which Android Bionic does not implement. The RMA build explicitly advances only the GameSpy submodule from `3e434803d95c206c065c6172536b45c357bf3e21` to [upstream PR #8](https://github.com/OpenXRay/GameSpy/commit/eb1e41cafc89e31e55df40d499d38a06557e5c04), retaining upstream authorship (Xottab-DUTY and contributors) and notices. This upstream correction keeps Android resolver threads joinable and joins them at cleanup, rather than faking cancellation. All other submodules stay pinned; the effective GameSpy revision is included in build provenance. Successful compilation and runtime behavior after this change remain unverified.
