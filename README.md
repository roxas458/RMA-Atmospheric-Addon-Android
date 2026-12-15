# RMA Atmospheric Addon — Android

Unofficial native Android adaptation of R.M.A. Atmospheric Addon 3.0.2 for S.T.A.L.K.E.R.: Shadow of Chernobyl 1.0006.

**Status: 0.1.0 development foundation. Not a playable port or APK.**

Target: ARM64 Android, native X-Ray runtime, mobile input and local game data. No Windows emulator is planned. The candidate engine is documented in [upstream integration](docs/UPSTREAM.md). Engine source import is pending license and dependency review.

## Local compatibility inventory

With Python 3.8+ and a legally obtained game installation with RMA 3.0.2 installed:

```powershell
python tools/audit_rma.py "C:\\Games\\RMA" -o rma-audit.json
python -m unittest discover -s tests -v
```

The report lists archives, loose scripts, configurations, shaders, Windows binaries and case conflicts. It does not modify game files, upload data, or validate playable compatibility. Keep reports and commercial assets local.

## Roadmap

- 0.1: upstream review and native baseline integration
- 0.2: resource compatibility and overlay mounting
- 0.3: configuration and Lua compatibility
- 0.4: graphics and shaders
- 0.5: mobile launcher and input
- 0.6: first experimental ARM64 APK after compilation succeeds

## Attribution

See [CREDITS.md](CREDITS.md) and [upstream integration](docs/UPSTREAM.md). Game and mod assets are not distributed. Original copyright and applicable licenses will be retained. No affiliation with GSC Game World or the original mod authors.
