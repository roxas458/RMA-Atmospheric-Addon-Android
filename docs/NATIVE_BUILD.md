# Native development build (0.2.0)

This repository currently builds a resource indexing library and CLI, not an X-Ray engine or APK.

## Host regression

```sh
cmake -S . -B build/host
cmake --build build/host
ctest --test-dir build/host --output-on-failure
python -m unittest discover -s tests -v
```

## Android cross compilation

Use CMake 3.22+, Ninja, and an installed Android NDK (r27 recommended for this standalone target). Select Android API 26 and ARM64. In a shell with ANDROID_NDK_HOME set:

```sh
cmake -S . -B build/android -G Ninja -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-26 -DBUILD_TESTING=OFF
cmake --build build/android
```

## Upstream integration boundary

Use an independently acquired, license-reviewed checkout of Eternal-Entropia/openxray-android. Run `python tools/check_upstream.py /path/to/checkout` to capture its exact revision, recursive submodule state and license file presence. This does not certify permission to redistribute. The upstream includes LuaJIT and luabind submodules; SDL2 and OpenAL Soft must be verified against its actual Android build configuration. Keep existing original notices; do not relabel GSC code as MIT. No engine sources are vendored yet.

## Resource contract

`rma-index BASE_DIR MOD_DIR` inventories top-level gamedata.db* and loose gamedata files. Loose mod files override base files by ASCII case-insensitive normalized paths. Duplicate case variants within one layer are rejected. The index is read-only and does not unpack archives. The upstream launcher installs its own overlay automatically; audit that behavior before integrating so it cannot overwrite RMA files. Actual archive decoding, launcher integration, dependency linking and engine boot remain pending.
