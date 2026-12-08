# Enigma Hub 1.8.0 — workspace features

Verified 2026-12-07. Local builds; no installation, restart, upload or public release.

## Changes

- Settings-only backups for Cube, Disk and Control. Website updates create a snapshot after download verification, before any app replacement; a backup failure blocks installation. Store edition takes daily snapshots while Hub runs and the companion is closed; this cannot guarantee a snapshot immediately before Windows updates a package. Manual backup and restore are in Settings → Installation. Retention is ten snapshots per product/channel. Cube restore merges settings into the current data file and preserves solve/training history. Control clipboard and screenshots are excluded.
- Website download queue with sequential execution, reorder/remove, stop after the active task, download pause/resume and retry with saved partial content after network errors. Restored queues require explicit resume. Servers ignoring Range restart from zero; a partial file is never installed. Complete SHA-256 verification is mandatory. Cancel deletes partial bytes. Installation cannot be paused. Store download/update controls remain in Microsoft Store.
- Quick-launch palette via Ctrl+Space in Hub or the tray. Optional global shortcut with three presets, conflict reporting and unregister on exit. Installed companions launch without revealing the Hub window. Search is local.
- Product/studio news subscriptions, unread counts, individual read marking and Mark all as read. Identifiers are independent of language. Older reader input without a release tag uses its URL/title as a fallback identity.

## Checks

- Website/PyQt5: **141 tests passed**, `build/update-1.8.0-tests.txt`.
- Store/PySide6: **139 passed, 2 skipped**, `../MicrosoftStore/build/hub-1.8.0-tests.txt`. The skipped website sibling-client imports passed in the website suite.
- New regressions cover interrupted and resumed HTTP ranges, ignored ranges, pause/resume using a real worker thread, cancellation, wrong hashes, cache reuse, queue order/persistence/error recovery and two sequential jobs.
- Backup regressions cover settings projection, preservation of Cube history, exclusion of Control private content, retention without deleting unrelated files, channel/hash/path validation, rollback after a mid-restore replacement failure, and backup failure before app replacement.
- Palette tests cover filtering, keyboard activation while Hub is hidden, hotkey conflicts and native-message dispatch. No live system-wide shortcut was registered during tests; Windows hotkey registration is mocked and message delivery is simulated.
- News tests cover persistence of subscriptions/read identifiers across language changes. Daily Store backup is exercised with isolated profiles.
- Offscreen UI rendered with Windows fonts: six languages at 820px, no horizontal overflow on Home, News or Settings; Installation, download queue and palette reviewed visually. Previews/log in `build/features-review/` and `build/features-review.txt`. These renders do not replace live multi-monitor/high-refresh display testing.

## Artifacts

- Website: `Output/1.8.0/EnigmaHub.exe`, `EnigmaHubSetup.exe`, `SHA256SUMS.txt`, `build-info.json`.
- Production Store: `../MicrosoftStore/output/Enigma-Hub-1.8.0.0-x64.msix`, unsigned for Store ingestion. Separate LOCAL-TEST package uses the isolated test identity.
- Archive validation: `build/verify_1_8.py`; checks embedded feature modules, 160 SVG icon variants, nine original news banners, MSIX contents/identity/channel, checksums and the installer's matching embedded application.

## Enigma Disk public Store check

Public Store product API returned HTTP 404 / product not found for Disk `9NZJ63S5JKJ5` in **MD and US**. The same endpoint returned HTTP 200 and the correct Enigma Control title for `9NRQSD287NGK` in both markets. Evidence: `build/check_disk_store.json` (UTC timestamp and response text). This proves absence from those public catalog queries, not the cause or current submission/certification status. That requires authenticated Partner Center inspection.
