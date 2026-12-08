# Enigma Hub 1.7.2 — icon clarity

Verified 2026-12-07.

- Language globe uses a clean native SVG at 20 logical pixels, replacing the small 16-pixel button rendering.
- Standard button icons use 20 logical pixels. UI strokes are 1.8 units on a 24-unit vector canvas; the default neutral icon color is #D5D0C9. Accent and disabled/secondary states retain their intended hierarchy.
- 152 generated SVG variants cover the current geometric icon set and its eight UI colors. Standard variants use Qt's native SVG icon engine; the custom renderer remains as a fallback for other colors.
- The previous Hub ICO contained only one 256-pixel frame. The replacement contains 16, 20, 24, 32, 40, 48, 64, 128 and 256 pixel PNG frames, each rendered independently from the existing Hub SVG.
- All 152 SVG files validated. Qt enumerated all nine ICO sizes. Button renders were reviewed with scaling factors 1, 1.25, 1.5 and 2; artifacts are under `build/icon-review/`.
- Existing workspace checks passed: 25 on PyQt5 and 25 on generated PySide6, including six-language layout, sidebar geometry, dialogs, menus and large icon rendering.
- Store payload includes the SVG icon plugin. Website packaging also includes it. Checksums and package contents are checked after building.

Website build is placed under `Output/1.7.2/` to avoid replacing the executable of the currently running Hub. `build_release.py --output` now supports that separate destination. The Store package is `../MicrosoftStore/output/Enigma-Hub-1.7.2.0-x64.msix`.

No public release, Store submission or installation is performed by this update. No force termination is used; viewing the new build requires the existing Hub to exit through its tray menu.
