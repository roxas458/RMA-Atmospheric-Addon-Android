# Upstream integration

Target: R.M.A. Atmospheric Addon 3.0.2 on Shadow of Chernobyl 1.0006, native Android arm64-v8a.

## Candidate sources (not yet imported)

- [Eternal-Entropia/openxray-android](https://github.com/Eternal-Entropia/openxray-android): initial Android/SOC baseline.
- [OpenXRay/xray-16](https://github.com/OpenXRay/xray-16): engine fixes and reference APIs. Upstream SOC support is incomplete.
- [TmLev/xray-16](https://github.com/TmLev/xray-16/tree/tmlev/shadow-of-chernobyl): SOC compatibility reference.
- [rolipayr15/OpenXray16-Android-Port](https://github.com/rolipayr15/OpenXray16-Android-Port): experimental Vulkan and storage integration reference, not a second runtime.

## Import gates

1. Pin exact upstream commit and recursive dependency revisions.
2. Review original GSC terms, upstream license and file-level notices; MIT for OpenXRay changes is not a blanket license for original GSC code. Review https://www.gsc-game.com/eula/ and https://www.gsc-game.com/guidelines/.
3. Import only authorized code without upstream Git metadata; preserve all copyright notices, licenses, and provenance. Record the source revision and local patches in this document.
4. Build one baseline before merging individual compatible changes. Do not copy entire parallel engines into the build graph.
5. Keep original game/mod assets and Windows binaries out of this public repository; use a locally supplied installation. No claim of RMA runtime compatibility until tested.

## Validation gates

- Inventory original base archives, mod overlay and Windows bin dependencies.
- Audit configuration, Lua API differences, asset formats and renderer/shader differences.
- Compile native ARM64 runtime; validate menu and campaign on physical Android hardware.
