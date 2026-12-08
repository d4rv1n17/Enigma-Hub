# Enigma Hub

Desktop launcher for Enigma Studio apps and games. Windows 10/11, per-user installation.

## Update 1.8.1

Quick launch has a new layout with separate application/game/command sections, original product icons, descriptive subtitles, clear actions and keyboard hints. Search includes subtitles, retains selection when possible and provides a localized empty state and result count. The popup adapts its height to results and available primary-screen space. Single-click launch, arrows, Enter and Escape are supported. A short opening fade respects reduced-motion preferences.

Includes the settings backups, optional global quick launch and local news subscriptions introduced in 1.8.0. Website download queues remain exclusive to the website edition; Microsoft Store manages Store downloads and package updates.

## Update 1.8.0

- Settings snapshots for Cube, Disk and Control, with restore under Settings → Installation. Website updates save a snapshot before replacing app files when automatic backups are enabled. A backup error blocks the update. Store updates are managed by Windows; Hub makes daily snapshots while running instead. Up to ten snapshots per product/channel are retained locally. Cube session history and Control clipboard/capture data are excluded; restoring Cube settings preserves current session history.
- Website downloads support a persisted sequential queue, reorder/remove, pause/resume and retry after a network interruption. Resume uses validated HTTP ranges; servers without range support restart safely. SHA-256 covers the complete file before installation. Restored queues wait for explicit resume. Cancel removes partial bytes. Pausing applies to downloading, not file installation. The Store edition opens Microsoft's download/update controls.
- Quick-launch palette for installed apps, games and Hub commands: Ctrl+Space inside Hub or Quick launch from the tray. An optional global shortcut can be enabled in General settings, with three combinations and conflict reporting. It can launch a companion without opening the Hub window.
- Local news subscriptions for Hub, Cube, Disk, Control and studio/game posts; unread counts, individual read tracking and Mark all as read. Read identifiers remain stable across interface language changes. No account is required.

## Update 1.7.4

News filters now paint their label and numeric badge in separate, fixed slots with consistent font metrics, so selection changes neither number position nor button width. The tray now opens a Qt-rendered panel with branding/version, installed-app quick launch, Settings, Updates and Quit. Its appearance no longer depends on Windows native menu styling. The panel stays inside the selected screen's work area, supports arrows/Tab/Enter/Escape, and does not reveal the Hub window when opened or used for launching a product. Quit and product launch are disabled during an active installation.

## Update 1.7.3

News has an editorial layout: a featured story, a responsive two-column collection, source filters with counts, and an illustrated reader. Original website banners are bundled for offline use and are shown without cropping embedded lettering or logos. Known image references are matched to this bundled collection; new/unrecognised artwork uses a product or studio fallback. Headline wrapping contributes to grid height so text, artwork and buttons do not overlap at narrower widths. English, Russian, Romanian, German, Spanish and French filter labels are included.

## Update 1.7.2

UI icons now use Qt's native SVG icon engine, with a consistent 20-pixel button size and stronger small-size strokes. The language globe has a clearer geometric drawing. The Hub Windows icon includes separately vector-rendered 16, 20, 24, 32, 40, 48, 64, 128 and 256 pixel frames for title bars, the tray and Windows scaling.

Regenerate UI variants with `tools/generate_ui_icons.py`; compile the existing Hub vector identity into ICO frames with `tools/build_app_icon.py`. Both consume repository assets and do not download artwork.

## Update 1.7.1

Studio news is now fetched directly from `https://enigmastudioo.com/src/news.js`, the same data file the website uses. Publishing a post there makes it available to Hub without rebuilding the app. Website stories and GitHub release notes share a chronological feed. Refresh happens at startup, first News visit, manually, and every 15 minutes while automatic checks are enabled. This is polling, not instant push delivery.

Website posts use their Russian/Romanian translations when available, with English fallback for other Hub languages. All available translations persist in the offline cache, so changing the interface language does not require a connection. A failed source preserves its previous posts while other sources can refresh. Removed stories are replaced on the next successful refresh. Website story buttons open the website in both editions; Store release update actions still use Microsoft Store.

The site's JavaScript is parsed strictly as bounded data literals; Hub never executes downloaded code. URLs, dates, response size and nesting are checked. An incompatible future website data format keeps the existing cache and reports a refresh failure.

## Update 1.7.0

- A logo-only startup animation with Escape support and reduced motion.
- Optically aligned sidebar branding and consistent banners using the original app logos.
- Hub stays in the notification area when its window closes. Use **Quit Hub** to exit; companion apps are never terminated.
- Direct Cube, Disk and Control shortcuts launch the requested app without revealing Hub. A closed Hub starts silently to provide the local launch broker.
- Installed apps offer **Create desktop shortcut** in Details and the library's overflow menu. Existing matching shortcuts are reused; unrelated links are protected. Store shortcuts use the package identity and survive package updates.
- Quick launch of installed apps from the tray, ordered by last launch; a temporary **Launching…** state prevents repeated clicks.
- Optional startup at Windows sign-in: a user-controlled setting for the website edition, Windows Startup settings for the Store edition. Startup opens Hub in the tray.
- Studio website news and GitHub release notes share an offline cache (website source added in 1.7.1).

Enigma Hub 1.4.0 adds **Enigma Control 4.1+**: displays, audio, screenshots, clipboard tools and workspace scenarios. Control is distributed as a verified full application package, with transactional updates, a file ownership manifest, full-package verification and removal that preserves user data. Hub discovers registered, autostart and running portable installations. Windows background startup launches Control without showing the Hub window. Exit Control from its tray before updating. Video recording/replay requires a separately provided local FFmpeg; Hub does not bundle it.

## Install

Download **EnigmaHubSetup.exe** from [Releases](https://github.com/d4rv1n17/Enigma-Hub/releases/latest). Setup lets you choose the installation folder and desktop shortcut. Remove Hub through Windows Settings → Apps. Product installations and personal preferences are preserved.

## Features

- **Unified ecosystem (1.3.0):** packaged Cube 3.3+ and Disk 2.1+ launch through Hub with one-use local launch tickets. Direct app shortcuts use Hub in the background. No account or internet is required for installed products.
- Hub manages website product updates; Microsoft Store manages Store package updates. Running apps are never killed to install an update; close the product before changing its installation. Closing Hub hides its window; **Quit Hub** exits without closing products.

- Enigma Cube and Enigma Disk installation, launch, update, and removal.
- Verified downloads using official release SHA-256 digests.
- Local game launch and links to the official game pages and stores.
- Release news with an offline cache.
- English by default, plus Russian, Romanian, German, Spanish, and French.
- Optional interface animations and a startup intro.
- Hub updates download in the background. Restart from the update button to install the new version.
- Search the catalog and library; filter favorites and sort by recent launches or name.
- Connect an existing Cube or Disk installation without reinstalling it.
- Favorite products and keep a local history of launches, installations and updates.
- Read full release notes inside Hub with formatted Markdown.
- Verify the main installed executable against the baseline saved after a verified Hub installation. This does not check every application data file.
- Export local diagnostics without local installation paths; clean cached product installers without removing apps.
- Switch languages immediately, choose whether to show the startup intro, and navigate with Ctrl+1–5 / Ctrl+K.
- Opening Hub again activates the existing window instead of starting another instance.
- Per-monitor HiDPI awareness, fractional scaling and vector-rendered navigation icons, logos and decorative artwork.
- A persistent transfer panel shows downloaded bytes, average speed and estimated download time. Downloads can be cancelled before installation starts; incomplete files are removed.
- Preflight free-space checks before product downloads and installation.
- Product updates read the installed EXE/registration version, recognize equivalent version formats, and skip downloading or reinstalling releases that are already installed (or older).
- Home offers quick launch for the three most recently used products that are still installed.
- Steam discovery supports non-default client/library locations and requires a completed installation.
- Failed settings writes preserve the previous file and show an error; UTF-8 BOM settings are supported.
- Failed Hub installation restores prior files and registration. Detached removal helpers clean up their temporary executable after exit.

## Development

Install Python 3.13+, install requirements.txt using pip, then run enigma_hub.py.

## Build a release

Create a virtual environment with Python 3.13 or newer, install requirements-build.txt, then run build_release.py. The Windows release is built with Python 3.15. Output/build-info.json records the runtime and package versions.

The Output directory contains EnigmaHub.exe, EnigmaHubSetup.exe, and SHA256SUMS.txt.

Increment VERSION in hub_update.py for each release. Publish a stable GitHub release tagged vMAJOR.MINOR.PATCH with EnigmaHubSetup.exe and SHA256SUMS.txt. Hub uses GitHub's SHA-256 release asset digest to verify the installer.

## Local data

Preferences and cached news live in %APPDATA%/EnigmaHub. Downloaded product installers are under downloads; Hub updates are under hub-updates. A failed Hub installation records update-error.log.

## Version 1.1.0

The website/GitHub edition has a unified graphite-and-yellow design, custom product artwork, searchable library, favorites, recent launches, local activity history, executable verification and diagnostics. News and the branded installer share the same visual style. Store packaging remains a separate future distribution channel.
