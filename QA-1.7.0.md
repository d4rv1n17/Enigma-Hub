# Enigma Hub 1.7.0 — update verification

Date: 2026-12-07.

## Delivered changes

Logo-only, time-based intro; optical sidebar alignment; shared product banner geometry with original logos; persistent tray; silent direct companion activation; installed-app quick launch ordered by recent use; desktop shortcut actions; optional background startup; temporary launch state and repeated-click guard. Website self-update explicitly exits the tray process before the installer waits for its PID. Website removal cleans only its own startup entry.

## Verification

- Website / PyQt5: **100 tests passed** (`build/update-1.7.0-tests.txt`).
- Store / generated PySide6: **98 passed, 2 skipped** (`../MicrosoftStore/build/hub-update-tests.txt`). The skipped checks import sibling website clients using paths that do not exist inside the generated source tree; these passed in the website suite.
- Fixed Store protocol and local-data routing: **5 tests passed** (`../MicrosoftStore/tests/test_store_channel.py`).
- Real subprocess checks: cold launch of Cube, Disk, Control and `--background` keeps Hub hidden; explicit Hub activation restores the existing instance. No duplicate Hub instance remains.
- Real Windows shortcut creation and repeated creation checked in a temporary folder. The user's desktop was not changed. Matching shortcuts are reused, and different existing links are protected.
- Closing a window and ending a companion process keep the tray/broker alive. Explicit exit does not terminate companions. Repeated launch clicks spawn once.
- Intro resize, Escape, single completion and reduced motion checked. Rendered intro contains no visible text or buttons.
- All six languages checked at 820, 1040 and 1440 window widths, including settings, library, product details and navigation. System fonts were explicitly loaded for offscreen Windows rendering.
- Banner pixel checks prevent the logo being covered by a filled border path. Raster logos keep their original aspect ratio. Reviewed renders are in `../MicrosoftStore/build/hub-update-review/`.
- MSIX packaging validation passed. Hub startup task is declared with `Enabled="false"` and `--background`; Store startup remains controlled by Windows.

## Distribution

- Website installer: `Output/EnigmaHubSetup.exe`, application: `Output/EnigmaHub.exe`.
- Production Store package: `../MicrosoftStore/output/Enigma-Hub-1.7.0.0-x64.msix`.
- Local-test Store package has a separate identity and is not for publication.

This update has been built locally. Publication to GitHub/site and Microsoft Store is separate; existing public installations have not been updated by this work.

## News source

News currently comes from public GitHub releases for Cube, Disk and Control, not the website article collection. Startup refresh depends on automatic checks; first entry and manual refresh also fetch news. Cached and bundled news remain available offline. There is no live website feed or push subscription.
