# Enigma Hub 1.7.4 — filter counters and tray panel

Verified 2026-12-07.

## Changes

- Replaced concatenated news-filter label/count text with separate painted slots. Both states use the same explicit font metrics, a dedicated number badge and stable size hints. Selection only changes colors/background, not width or numeric position.
- Replaced the Windows native context menu with a Qt popup, ensuring consistent styling. Includes branding/version, background status, Open Hub, installed-app quick launch ordered by recent use, Settings, Updates and Quit.
- Panel placement is clamped to the cursor screen's work area. Arrow/Tab navigation, Enter activation and Escape dismissal are supported. Showing the panel and launching companions do not restore the hidden Hub window. Quit and product actions are disabled while an installation is active.
- Added a vector power icon in the existing icon system; generated UI assets now contain 160 variants.

## Verification

- Website suite: **119 tests passed** (`build/update-1.7.4-tests.txt`).
- Store/PySide6 suite: **117 passed, 2 skipped** (`../MicrosoftStore/build/hub-1.7.4-tests.txt`). The skipped sibling website-client imports are covered by the website suite.
- Explicit regression checks compare every filter button's geometry and number rectangle before/after switching sources. Twenty-post data exercises double-digit counters.
- Tray tests cover correct installed-product callbacks, hidden Hub behavior, disabled actions during installation, work-area bounds, initial focus, arrows and Escape.
- Six-language filter layouts checked at 820 and 1040 widths. All six tray languages rendered and checked for sufficient button width. Qt5 previews: `build/tray-filter-review/`; Qt6 previews: `../MicrosoftStore/build/tray-filter-review/`.

## Builds

Website: `Output/1.7.4/EnigmaHub.exe` and `Output/1.7.4/EnigmaHubSetup.exe`. Store: `../MicrosoftStore/output/Enigma-Hub-1.7.4.0-x64.msix`.

Local builds only; no public release, installation or restart of the current Hub. Suggestions for future backups, resumable download queues, global quick launch and unread-news tracking are not implemented as part of this update.
