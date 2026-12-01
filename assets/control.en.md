# Your workspace, under control

Manage display layouts, resolution, refresh rate and rotation; adjust system and app volume; save workspace scenarios and automate them by app or display connection.

**Snap:** capture regions, windows and monitors, annotate, redact, recognise text locally, and pin images above your desktop. **Clip:** search encrypted local clipboard history, collections and paste queues. **Recorder:** record video with optional microphone/system audio and save instant replays.

## Install and update
Enigma Control 4.1+ requires an installed Enigma Hub 1.4+. Choose an installation folder here. Hub downloads the official package, checks SHA-256 and stages all files before replacing them. Product updates are checked at startup and periodically when enabled; use Update to install an available version. Restarting Hub is required when Hub itself is updated.

Before updating or removing Control, choose **Exit** in its tray menu. Closing its window only hides it. Hub never interrupts a recording. Use **About → Open Enigma Hub** for updates. Existing shortcuts and Windows autostart route through Hub; background startup does not show Hub's main window.

## Your data stays yours
Preferences, captures, recordings and clipboard history are kept separately in `%LOCALAPPDATA%/EnigmaControl`. Updating/removing the app preserves them. Hub removes only files listed in its package manifest. Existing portable versions can be connected with **Locate installed app**; update through Hub once to enable full-package verification and removal.

## Optional recording engine
Screenshots work immediately. Video recording and replay need a local FFmpeg build with gdigrab, DirectShow, H.264 and AAC, next to EnigmaControl.exe or on PATH. FFmpeg is not downloaded or bundled by Hub. Windows OCR uses installed recognition languages. Protected content and exclusive fullscreen may not be capturable.
