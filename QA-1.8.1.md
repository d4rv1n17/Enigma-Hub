# Enigma Hub 1.8.1 — quick launch and Store data relocation

2026-12-08. Supersedes the unsubmitted 1.8.0 package.

## Changes

- Redesigned quick launch with application/game/Hub-command sections, counts, descriptive subtitles, original icons and reserved action labels. Vector row backgrounds and consistent font metrics keep selection geometry stable. Single click, arrows, Enter from search/list and Escape work; subtitle terms participate in search. A localized empty state, result count and keyboard hints replace the plain list. Height adapts to results and available primary-screen space. A 140ms opening fade respects reduced motion.
- Includes the settings backups, optional global shortcut, news subscriptions/read tracking and website download queue from 1.8.0. Store downloads remain managed by Microsoft Store.
- Live testing found Windows' standard LocalState junction for apps moved to another volume. Settings backups now resolve only a fixed WpSystem/<current token SID>/AppData/Local/Packages/<exact family>/LocalState target. UNC paths, another SID/family, traversal and extra suffixes are rejected. Physical target/profile/files still pass all ordinary anti-reparse checks. Website folder rules are unchanged.

## Verification

- Website suite: 146 tests passed, build/update-1.8.1-tests.txt.
- Store suite: 144 passed, 2 skipped; build/hub-1.8.1-final-tests.txt in MicrosoftStore (run from sources/hub; a separate earlier run from the wrong directory failed imports and was discarded).
- New tests cover six-language palette creation (including event-handler exceptions), group metadata, zero results, selection, Escape, single-click activation and Enter from the list; exact Store relocation identity and physical-path validation.
- Six-language previews: build/quick-redesign/. Text and icons reviewed at native sizes. Small displays retain scrolling; the default seven entries fit fully on the primary desktop used for the live check.
- Installed isolated LOCAL-TEST Store build 1.8.1.10 and launched through its registered Windows identity. New quick launch opened, filtered Disk, and Enter successfully started the test Store Disk 2.1.0.1 through Hub. News fetched 20 real stories (13 website, 7 releases). Settings/Installation opened. The initial backup attempt exposed the relocation issue fixed above.
- Both the source companion profile and Hub backup destination resolve through the checked Store relocation boundary. A temporary settings-only snapshot was successfully created from the real relocated test Cube profile. The full real-profile scenario then saved a snapshot into the relocated test Hub's backup directory; source settings/history were not changed. Normal website/production Store profiles were not written.
- Windows RegisterHotKey/UnregisterHotKey succeeded for Ctrl+Alt+K. Ctrl+Alt+Space and Ctrl+Shift+Space were already in use and correctly reported unavailable. No keyboard events were injected into other apps. Native-message routing is covered by simulated-message tests.

Final isolated Store build **1.8.1.12** was installed and launched. The real UI confirmed **Settings backup saved** for Cube and then **Settings restored. Open the app to use them.** when restoring that newly created test snapshot. Only the isolated test Cube profile was restored; production/website profiles were untouched.

Production package `Enigma-Hub-1.8.1.0-x64.msix` SHA-256: `fe61e0568fa36e6dd7cd1d74bf5b36904b6dc8cc04d536b6dca0977e09ad3fee`. Archive verification confirms the final backup-context fix is embedded. Website executable/setup and MSIX checksums are verified by build/verify_1_8_1.py.

Uploaded the production package, saved bilingual release notes and the existing runFullTrust capability justification (423 characters, within Microsoft's 500-character limit). Partner Center confirmed package **Validated** and accepted **Submission 3 / 1152921505702634147**, showing **Update in certification**. Existing published Hub remains available; certification approval/publication is pending Microsoft.
