# Enigma Hub 1.7.3 — editorial news layout

Verified 2026-12-07.

## Changes

- Removed the abstract, unevenly composed bulletin illustration from the News header.
- Added a compact title/refresh header, All / Studio / Releases filters with counts, a featured story and a responsive collection with at most two columns.
- Bundled nine original website banners (427,360 bytes total). Artwork is centered, retains its colors and is contained without cropping text or logos. Known feed image references select their corresponding banner; other references use the product/studio fallback. No additional image downloads were introduced.
- Added source/date badges, aligned read buttons, card hover outlines and an illustrated article reader.
- Made grid height depend on wrapped headline/body height. This fixes image/badge overlap and clipped text when reflowing cards or using longer translations.
- Shared immutable QImage data is cached to avoid repeated full-resolution decoding during filtering, language changes and refreshes.
- Existing news fetching, translations, per-source offline cache, refresh timing and Store editorial-link behavior are retained.

## Verification

- News tests: 16 passed on PyQt5 and 16 on generated PySide6, including source filters, empty results, retained cache and card geometry with deliberately long headlines.
- Workspace tests: 25 passed on each binding, including catalog reflow, six-language layouts, dialogs and sidebar geometry.
- Real website data rendered at 820, 1040 and 1440 widths in all six interface languages without horizontal overflow.
- Featured story, multi-card collection and reader visually reviewed. Renders: `../MicrosoftStore/build/news-design-review/`.
- Store package contains all nine banners and the WebP decoder; website package content and checksums are checked after build.

## Builds

Website installer: `Output/1.7.3/EnigmaHubSetup.exe`. Application: `Output/1.7.3/EnigmaHub.exe`. Store package: `../MicrosoftStore/output/Enigma-Hub-1.7.3.0-x64.msix`.

These builds are local. No publication, installation, process termination or restart of the user's running Hub was performed for this change.
