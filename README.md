# Enigma Hub

Desktop launcher for Enigma Studio apps and games. Windows 10/11, per-user installation.

Enigma Hub 1.4.0 adds **Enigma Control 4.1+**: displays, audio, screenshots, clipboard tools and workspace scenarios. Control is distributed as a verified full application package, with transactional updates, a file ownership manifest, full-package verification and removal that preserves user data. Hub discovers registered, autostart and running portable installations. Windows background startup launches Control without showing the Hub window. Exit Control from its tray before updating. Video recording/replay requires a separately provided local FFmpeg; Hub does not bundle it.

## Install

Download **EnigmaHubSetup.exe** from [Releases](https://github.com/d4rv1n17/Enigma-Hub/releases/latest). Setup lets you choose the installation folder and desktop shortcut. Remove Hub through Windows Settings → Apps. Product installations and personal preferences are preserved.

## Features

- **Unified ecosystem (1.3.0):** packaged Cube 3.3+ and Disk 2.1+ launch through Hub with one-use local launch tickets. Direct app shortcuts open Hub and then the selected product. No account or internet is required for installed products.
- Hub manages product updates. Running apps are never killed to install an update; close the product before changing its installation. Closing Hub does not interrupt a running product. When applicable, the window closes to a quick-launch tray menu; **Quit Hub** exits without closing products.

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
