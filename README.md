# Klipwerk

<div align="center">

![Klipwerk Icon](assets/icon.png)

**A modern, fast desktop app for downloading videos and music from YouTube and 1000+ sites.**

[![GitHub release](https://img.shields.io/github/v/release/MohsinSyed130605/Klipwerk?style=flat-square)](https://github.com/MohsinSyed130605/Klipwerk/releases)
[![License: BSD-3-Clause](https://img.shields.io/badge/License-BSD_3--Clause-blue.svg?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-blue?style=flat-square)](https://github.com/MohsinSyed130605/Klipwerk/releases)

</div>

---

## 📥 Download

| Operating System | Architecture | Package | Filename | Download |
| :--- | :--- | :--- | :--- | :---: |
| **Windows** | x64 | Setup Installer | `Klipwerk-Setup-x64.exe` | [⬇ Download](https://github.com/MohsinSyed130605/Klipwerk/releases/latest/download/Klipwerk-Setup-x64.exe) |
| **Linux** | x86_64 | AppImage | `Klipwerk-x64.AppImage` | [⬇ Download](https://github.com/MohsinSyed130605/Klipwerk/releases/latest/download/Klipwerk-x64.AppImage) |
| **Linux** | arm64 / aarch64 | AppImage | `Klipwerk-arm64.AppImage` | [⬇ Download](https://github.com/MohsinSyed130605/Klipwerk/releases/latest/download/Klipwerk-arm64.AppImage) |

> On first launch, Klipwerk locates FFmpeg on your `PATH` and, if it's missing, downloads a static build for your OS and architecture.

---

## ✨ Features

- 🎬 **1000+ sites** — YouTube, YouTube Music, Vimeo, Twitch, SoundCloud, TikTok, Reddit and more (powered by [yt-dlp](https://github.com/yt-dlp/yt-dlp))
- 📐 **Video formats** — up to 4K (2160p), 1440p, 1080p, 720p, 480p, 360p in MP4, WebM, AVI and MKV
- 🎵 **Audio extraction** — MP3, M4A, FLAC, WAV, Opus, Best Audio, with tags and embedded cover art
- ⏯️ **Pause & Resume** — pause any download and continue from the partial file; cancelling cleans it up
- 💾 **Queue persistence** — the queue is restored (in a ready state) on next launch
- 🕘 **Download history** — reopen a file or folder or re-download an item; duplicates are checked against history too
- 💬 **Subtitles & SponsorBlock** — download/embed subtitles in chosen languages; mark or remove sponsor segments
- 🍪 **Browser cookies** — sign in with Firefox, Chrome, Chromium, Edge or Brave for age-restricted and private videos
- 📜 **Playlist picker** — choose which items from a playlist to import
- 📑 **Batch URL import** — paste many links at once with quality presets and optional auto-start
- 🛡️ **Safe filenames** — output names include the video id so downloads never overwrite each other
- ⚡ **Concurrent downloads** — up to 5 at a time with individual progress, speed, ETA and cancellation
- 📋 **Clipboard watcher** — detects copied media links
- 🔄 **yt-dlp updater** — one-click update, including in packaged builds (standalone binary)
- 🎨 **Dark claymorphic UI** — dark mode only, crisp typography
- 🔔 **Toast notifications** — with direct file reveal in Explorer / Linux file managers

---

## 🚀 Getting Started

### Windows
1. Download **[Klipwerk-Setup-x64.exe](https://github.com/MohsinSyed130605/Klipwerk/releases/latest/download/Klipwerk-Setup-x64.exe)**.
2. Run the installer and launch Klipwerk from the Start menu or Desktop.

### Linux
1. Download **[Klipwerk-x64.AppImage](https://github.com/MohsinSyed130605/Klipwerk/releases/latest/download/Klipwerk-x64.AppImage)** (or **[Klipwerk-arm64.AppImage](https://github.com/MohsinSyed130605/Klipwerk/releases/latest/download/Klipwerk-arm64.AppImage)**).
2. Make it executable:
   ```bash
   chmod +x Klipwerk-*.AppImage
   ./Klipwerk-*.AppImage
   ```

---

## 💻 Run from Source

**Requirements:** Python 3.10+

```bash
git clone https://github.com/MohsinSyed130605/Klipwerk.git
cd Klipwerk
pip install -r requirements.txt
```

- **Windows:** Double-click `run.bat` or run `python main.py`
- **Linux:** Run `./run.sh` or `python3 main.py`
  *(On Linux, ensure Tkinter is installed: `sudo apt install python3-tk`)*

*(Optional)* For clipboard watching on Linux, ensure `xclip` or `wl-clipboard` is installed:
```bash
sudo apt install xclip      # Debian / Ubuntu / Mint
sudo dnf install xclip      # Fedora
```

---

## 🔨 Building Releases

### Windows (Installer)
Run:
```cmd
build.bat
```
Produces:
- `.\Klipwerk-Setup-x64.exe` (Inno Setup installer wizard)

### Linux (AppImage & Binary)
Run:
```bash
chmod +x build.sh
./build.sh
```
Produces:
- `.\Klipwerk` (Standalone Linux executable)
- `.\Klipwerk-x64.AppImage` (Universal Linux AppImage)

---

## 📋 Supported Sites

Any site supported by yt-dlp, including:
YouTube • YouTube Music • Vimeo • Twitch • SoundCloud • Twitter/X • TikTok • Instagram • Reddit • Dailymotion • and [1000+ more](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)

---

## 📄 License

Klipwerk is open-source software licensed under the [BSD 3-Clause License](LICENSE).

Third-party libraries, engines (such as yt-dlp and FFmpeg), and font assets retain their respective open-source licenses as documented in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

---

## 🙏 Credits

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — the core download engine
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) — modern Python UI framework
- [Phosphor Icons](https://phosphoricons.com) — crisp vector icon system
- [Vividl](https://github.com/Bluegrams/Vividl) — UX inspiration

