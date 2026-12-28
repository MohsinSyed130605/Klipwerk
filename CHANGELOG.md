# Changelog

All notable changes to **Klipwerk** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.1.0] - 2026-12-28

### Added
- **Real Pause & Resume**: pause any active download while preserving `.part`/`.ytdl` files and resume from where it left off; cancelling cleans up partial temp files. Added toolbar Pause / Resume all toggle.
- **Queue Persistence & Download History**: `queue.json` persists the queue (restored in ready/paused state on launch, toggleable in Settings); `history.json` (capped at 1000 entries) powers a new **History** sidebar view with Open file, Folder, Re-download, and confirmed Clear history.
- **Subtitles & SponsorBlock**: download/embed `.srt` subtitles (with auto-generated toggle and comma-separated language list) and SponsorBlock chapter marking or segment removal.
- **Browser Cookies**: select `firefox`, `chrome`, `chromium`, `edge`, `brave`, or `safari` cookies in Settings (applied to both downloads and playlist/info fetching).
- **Playlist Item Picker**: modal checklist dialog (`ui/playlist_dialog.py`) with durations, Select all / Select none, and toolbar quality/format applied to imported items.
- **Friendly Error Messages**: `core/errors.py` maps common yt-dlp failures (private, age-restricted, geo-blocked, unsupported URL, unavailable, network timeout, HTTP 403/429) to plain-language hints.
- **Standalone yt-dlp Self-Updater for Packaged Builds**: frozen builds download the latest standalone `yt-dlp` binary into `<config_dir>/bin/` (no system Python required), with `yt-dlp.exe -U` fallback on Windows.
- **Tests & CI**: added `tests/test_core.py` (13 headless pytest unit tests) and `.github/workflows/ci.yml` (`ruff`, `compileall`, `pytest`).

### Changed
- Default output filename template changed to `"%(title).120s [%(id)s].%(ext)s"` with `"overwrites": False` and `"continuedl": True` so identically titled videos never overwrite each other.
- Duplicate detection checks the visible queue, completed files on disk (`[id]` matching), and download history.
- `ClipboardWatcher.start()` initializes `_last` from the current clipboard so an existing link at launch is not re-triggered.
- `Downloader.update_workers()` swaps a `threading.Semaphore` on a fixed 5-thread pool instead of tearing down and recreating the executor.
- `_tag_media_file()` skips stray thumbnail cleanup when a custom title is set and only removes companion images modified within the last 5 minutes.
- Pinned `requirements.txt` dependencies with upper bounds.
- Bumped version metadata (`version_info.txt`, `installer.iss`, release scripts) and documentation to `1.1.0`.

### Removed
- Removed dead dark/light theme toggle plumbing (`_toggle_theme`, `on_theme_toggle`, `update_theme_icon`, and the `"theme"` setting); Klipwerk is strictly dark-themed.

### Fixed
- Escaped literal square brackets in `find_existing_download()`'s glob pattern so `[<video_id>]` files are reliably detected.
- Added missing `show_update_badge()` / `hide_update_badge()` methods in `ui/sidebar.py`.

---

## [1.0.0] - 2026-09-24

### Added
- **Initial Release of Klipwerk** — modern, fast, cross-platform desktop video & music downloader.
- **Cross-Platform Support (Windows & Linux)**:
  - Native OS configuration paths: `%APPDATA%/Klipwerk` on Windows, `$XDG_CONFIG_HOME/Klipwerk` (`~/.config/Klipwerk`) on Linux.
  - Cross-platform file revealing in native desktop environments (Windows Explorer `/select`, Linux file managers & `xdg-open`).
  - Native runtime guards for Windows DWM immersive dark mode and GDI font registration.
  - Universal Tkinter window icon handling via PNG.
- **Dynamic Multi-Architecture FFmpeg Auto-Downloader**:
  - Automatically detects OS and CPU architecture on startup.
  - Supports static automated builds for Windows x64 and Linux (x86_64 and arm64/aarch64).
  - Multi-format archive extraction supporting both `.zip` and `.tar.xz`.
  - Sets executable permissions (`chmod +x`) on Unix binaries.
  - Automatic system PATH detection (`shutil.which("ffmpeg")`) avoids unnecessary downloads when installed via package manager.
- **Release Packaging**:
  - **Windows Installer**: `Klipwerk-Setup-x64.exe` via Inno Setup 7, bundling licenses, icons, and start menu/desktop shortcuts.
  - **Windows Standalone**: `Klipwerk-Portable-x64.exe` single-file portable executable.
  - **Linux AppImage**: `Klipwerk-x64.AppImage` portable distribution package with standard AppDir recipe (`scripts/package_appimage.sh`).
- **Launch & Build Automation**:
  - Added `run.sh` and `build.sh` for Linux.
  - Added `run.bat` and `build.bat` for Windows.
- **Documentation**:
  - Platform/Architecture release matrix in `README.md`.
  - Comprehensive `THIRD_PARTY_LICENSES.md` documenting yt-dlp, FFmpeg, CustomTkinter, Mutagen, and Phosphor Icons under BSD 3-Clause license.
