# 0.3.0 native engine baseline

Pinned upstream: [Eternal-Entropia/openxray-android at 1b84cfbc](https://github.com/Eternal-Entropia/openxray-android/tree/1b84cfbc5efa3e9af942164e5a3c2dde43b77f51).

The upstream Android Gradle project uses JDK 17, Gradle 8.2, Android SDK 34, NDK 27.0.12077973, CMake 3.22.1, arm64-v8a and LuaJIT. Its CMake Android target list includes xrCore, xrGame, xrEngine, xrLuaJIT, xrLuabind, SDL2, OpenAL and xrRender_GL.

## Prepare and build

Review upstream LICENSE, License.txt and GSC's terms first. The tool uses a separate checkout with recursive submodules; it does not republish upstream source or assets. Install the upstream Android build requirements and set ANDROID_HOME/JAVA_HOME. From our repository:

```sh
python tools/build_upstream_android.py ../openxray-android-baseline --reviewed-terms
python tools/build_upstream_android.py ../openxray-android-baseline --reviewed-terms --build
```

This invokes the actual upstream Gradle debug build, not the standalone resource-index CMake target. The output is an upstream baseline APK, not an RMA adaptation. The ELF inspection checks for expected ARM64 native libraries; library naming may differ and should be checked against the actual artifact. It is not a linker or device validation. Never distribute a debug build as a production release.

## RMA risks to resolve before device launch

The upstream launcher can overwrite loose scripts and shader files and replaces fsgame.ltx. Its bundled SoC fsgame contains archive mount entries required by the runtime. Do not point the unmodified launcher at a sole copy of original RMA files. Use a disposable test copy. Audit the overlay and reconcile configuration rather than blindly disabling extraction or restoring retail fsgame. Keep mod assets local. Actual archive decoding is delegated to the upstream X-Ray runtime; RMA archive compatibility is not yet demonstrated.

## Lua

```sh
python tools/check_lua.py /path/to/RMA/gamedata --luajit luajit
```

The syntax checker loads/compiles loose scripts without calling them. It cannot validate game-specific globals, bindings, callbacks or scripts inside archives. Runtime Lua compatibility requires xrGame boot with actual RMA resources.

## Status

No upstream source vendored or merged, no real APK built or tested, no RMA renderer or LTX patches applied. No automatic builds configured. Upstream terms and copyright remain unchanged.
