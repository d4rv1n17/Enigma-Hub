# Enigma Hub 1.6.0 brand, About and intro verification

Date: 2026-12-02.

- Qt 5 enumerates the Windows Display Semibold face as `Segoe UI Variable Display Semib`. The wordmark now selects that actual face and uses 17 logical pixels, matching Control's sidebar; its intro uses 38 pixels. The regular family's nearest DemiBold match is no longer used.
- The home SVG embeds the original Cube, Disk and Control PNG logos with the `xlink` namespace Qt 5 supports. Rendered the finished artwork to verify that all three appear.
- About is a separate sixth page with localized content, version, product details, website, release history, source and support links. Language changes retain About; product details still select Discover. Layout checks now include About in all six languages at 820/1040/1440 pixels.
- The 3.4-second intro adds shaded faces, a restrained light sweep and orbit, tracked studio caption and a whole-overlay fade. Escape/skip, reduced motion, focus containment, precise timing and hidden background startup are retained.
- Rendered home, About and intro; fixed About's stale horizontal size hint during language/width changes.

## Previous 1.5.0 interface verification

Date: 2026-12-02.

- Uses Control's Segoe UI Variable Display family for the live vector/text brand and headings; the installer uses the same brand component.
- One restrained graphite, warm gray, white and #F4CC0C palette covers navigation, cards, library, settings, dialogs, menus and transfers. Home has compact recent launchers and product rows; catalog tiles reflow to one, two or three columns.
- The startup overlay assembles three cube faces, reveals the wordmark and fades out in 3.02 seconds. It can be skipped with a button or Escape, follows window resizing, respects reduced motion and can be previewed from settings. Control background startup retains its hidden behavior.
- The local activation timeout is owned by its socket; deleting a finished socket cancels its timeout instead of invoking a deleted Qt object.
- Rendered home, catalog, library, settings and intro at 1120×760. Layout checks include all six languages at 820/1040/1440 pixels; intro checks cover resize, keyboard cancellation, one-time completion and reduced motion.

## Previous 1.4.0 / Control 4.1.0 verification

Date: 2026-12-02.

- 85 Hub tests and 11 Control checks passed locally; the real Python/C# claim protocol accepted Control and rejected replay/wrong-product claims.

- Control is a third catalog/library product with localized metadata, original product logo, dedicated artwork, English/Russian guides, release news and ordinary Hub installation/update controls.
- Control packages use staged ZIP installation, rollback, complete file hashes and ownership-based removal. Tests cover replacement/registration failures, corrupt files, unsafe paths, alias/case collisions, missing assets, portable adoption, and preservation of personal files and optional FFmpeg.
- Hub detects Control through its uninstall entry, a quoted Windows startup command or the running portable process. Launching another installed copy while an old portable copy is still running produces guidance instead of activating the wrong version.
- The actual Hub entry point was tested with background Control startup: neither the main window nor intro appeared, and normal second-instance activation restored the window.
- The C# client accepted a live Python Hub ticket and rejected replay and Cube tickets. Control storage checks passed for recovery, preserved damaged files, locked settings and null scenario names. Source builds succeeded.
- FFmpeg is deliberately not bundled; video/replay needs a separately provided local engine. Captures, preferences, recordings and encrypted history remain in the existing data directory. A running user Control instance was left untouched.

## Previous 1.3.2 taskbar launch verification

Date: 2026-11-22.

- The installed Start-menu shortcut had no System.AppUserModel.ID, while the process used EnigmaStudio.EnigmaHub. Windows launch/pinning could resolve the identity as a filename rather than the registered app.
- Hub shortcuts now persist the same identity using the native Shell IPropertyStore, with proper COM lifetime and a copied LPWSTR value. Process identity uses a typed Windows API call and the shared constant. Shortcut creation failures are reported to the installer instead of silently ignored.
- 69 tests passed, including real shortcut property save/reopen, repeated identity writes, preservation of executable and arguments, and the native variant layout.
- The existing Hub shortcut was backed up and repaired on the affected PC. Windows app inventory reported EnigmaStudio.EnigmaHub, and launching that returned app identity opened the Hub window with no error dialog observed.

## Previous 1.3.1 setup recovery verification

Date: 2026-11-21 (client time).

- Reproduced the missing prerequisite: an unregistered Output copy could offer a product update although no supported Hub was installed.
- Product install/update now checks the registered installation marker and actual Hub executable version before downloading or starting a worker. Six-language messages explain installing Hub with EnigmaHubSetup.exe and reopening it from Start.
- Cube 3.3.1 quiet setup returns a normal failure even when stderr is None or unusable. The original error is saved locally; Hub displays a fresh setup error rather than just exit code 1.
- 66 Hub tests and 247 Cube tests passed, including the new prerequisite and missing-stderr regressions.
- On the affected PC, Hub 1.3.0 was installed normally. Retrying the real Cube update through Hub succeeded: 3.2.1 to 3.3.0 in the previously selected installation folder, with SHA-256 verification and refreshed Hub state.

## Previous 1.3.0 ecosystem verification

Date: 2026-11-21. Windows x64; Python 3.15 / PyQt5; .NET SDK 10.0.401.

- 64 Hub tests passed, including live loopback ticket validation, replay/wrong-product rejection, exact executable process detection, custom-path routing, tray actions, safe quitting and forwarding product launch requests to an already running Hub.
- The complete Cube suite passed: 245 tests, including the changed settings action and packaged launch/update behavior.
- The real C# HubLink source passed version/endpoint checks. Cross-process Python/C# checks accepted a Disk ticket and rejected replay and Cube tickets.
- Hub 1.3.0, Cube 3.3.0 and Disk 2.1.0 application/installers built successfully. Disk's installer built without compiler warnings; app restore reported NU1900 because the sandbox could not fetch NuGet advisory data.
- Real packaged Cube and Disk processes consumed Hub tickets, opened visible windows, continued running after the broker was shut down, and exited cleanly. Cube used an isolated data profile. No existing product install was replaced; no scan or timer was started. No Disk scheduled task was present or modified.
- Release coordination and recovery requirements are recorded in [ECOSYSTEM.md](ECOSYSTEM.md). The dependent product releases must follow Hub 1.3.0, not precede it.

## Previous 1.2.3 verification

Date: 2026-11-19. Environment: Windows 11 x64, Python 3.15.0, PyQt5 5.15.11 / Qt 5.15.2.

## Results

- 52 automated tests passed, covering navigation, settings, library, news, product version detection, downloads, cancellation, installation, rollback, removal and single-instance startup.
- 22 interface checks passed separately at Qt scale factors 1.25 and 1.5. Layout tests cover 820/1040/1440-pixel window widths and six interface languages; all four settings sections are checked in every language.
- A real Hub 1.2.2 application payload from the verified public release was installed in a dedicated test directory, with a separate uninstall-registry key and uniquely named shortcut. The current installer implementation waited for its process to exit, upgraded it to the actual 1.2.3 executable and relaunched it. File hashes, installed version and registry version matched the new build.
- The compiled uninstaller removed the test Hub, preserved a control personal file and cleaned up its detached temporary executable. The test's registry entry, shortcut and test directory were then removed.
- Website, both studio game pages, Google Play and Hub support links returned HTTP 200.
- A scan of tracked text source for common credential/private-key patterns found no matches. GitHub CI also runs syntax checks, regression tests and the Python-package advisory audit.

## Fixed during this review

- Settings write failures are handled without an uncaught GUI exception, preserve the previous on-disk settings and show a readable error. UTF-8 BOM settings are accepted.
- Incomplete product/installer staging files are cleaned after network or copy failures.
- Failed Hub installation restores the previous executable files and registration. Partial registry writes are also rolled back.
- Hub-update cache paths reject links/junctions and invalid version paths. An update withdrawn from the feed no longer leaves a stale install button.
- Steam discovery reads the client's registered path and additional libraries; incomplete game downloads are not treated as ready installations. Invalid saved links/executables are rejected.
- Closing while background requests finish hides the window immediately. Reopening cancels the pending close and restores usable controls, while preserving a maximized window.
- Removal waits for the original installer process, tolerates brief file-handle teardown and cleans the detached helper. Quiet-mode recovery failures no longer hide the original installation error.

## Scope and remaining limitations

- The native lifecycle check used isolated registration/shortcut names and the current installer entry point with real old/new executable payloads. Normal user installations and their files were not replaced by the audit.
- Steam discovery was verified with controlled client/library manifests; launching purchased studio games through real store accounts was not exercised.
- This is not a clean-machine Windows 10/11 compatibility matrix, a penetration test or a complete audit of native Qt components. Advisory checks cover published Python-package advisories.
- Windows binaries remain unsigned, as previously agreed. SmartScreen reputation and publisher signing are separate from this functional verification.
