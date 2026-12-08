# Enigma Hub 1.7.1 — website news

Verified 2026-12-07.

## Behavior

- Hub reads the public `https://enigmastudioo.com/src/news.js` used by the studio website. No website deployment or separate manually maintained feed was required.
- A real request returned 13 studio stories. Translated Control, Hub and Disk announcements were checked against the published data.
- Website stories and GitHub releases appear in chronological order. A website story precedes a same-date release, independently of request completion order.
- Startup, first News entry, manual refresh and a 15-minute timer refresh the feed. Automatic startup/timed refresh obeys automatic checks. Hub must be running; there is no push subscription.
- Source requests run concurrently off the UI thread with eight-second timeouts. A failed source preserves its cached items; other sources can update. A successful source replaces its previous snapshot, including removal of withdrawn entries.
- Translations are cached together. Russian and Romanian use site translations; other unsupported website languages fall back to English without another request.
- Website stories use “Read story” and open the website from the reader in both editions. Store release-update actions continue to use Microsoft Store.
- The data parser does not execute downloaded JavaScript. Only the website's array/object/literal assignment is accepted. Size, nesting, duplicate keys, dates and destination URLs are checked. An incompatible data format reports an error while keeping the cache.

## Checks

- Website / PyQt5: **114 tests passed** (`build/update-1.7.1-tests.txt`).
- Store / PySide6 full regression: **111 passed, 2 skipped** (`../MicrosoftStore/build/hub-1.7.1-tests.txt`). Skips are sibling-client imports whose website paths do not exist under the generated tree; the website suite covers these checks.
- Final Store news checks after label/order refinements: **14 passed** (`../MicrosoftStore/build/news-1.7.1-final-tests.txt`).
- Covered data syntax and malicious suffixes, duplicate/oversized/deep input, invalid links/dates, translations, per-source cache preservation, removal, timer preferences and Store website actions.
- Live-data render reviewed in English and Russian; all six interface languages checked at 820, 1040 and 1440 widths with no horizontal overflow. Images: `../MicrosoftStore/build/hub-1.7.1-review/`.

## Distribution

Version: website 1.7.1, Store 1.7.1.0. Local installer: `Output/EnigmaHubSetup.exe`. Production Store package: `../MicrosoftStore/output/Enigma-Hub-1.7.1.0-x64.msix`.

These are local builds. No upload, Store submission, installation or public release was performed for this update. Existing public clients need the new application version before they can use the website source.
