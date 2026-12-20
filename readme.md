# XYL-MP3-A30 Video Converter

A cross-platform (**macOS** & **Windows**) GUI video converter built specifically for **XYL-MP3-A30** (and compatible `P20` / Bluetooth 5.4 mini MP3/MP4 players).

## Why this tool exists
Compact MP3/MP4 players like the **XYL-MP3-A30** fail to play standard `.mp4`, `.mkv`, or regular `.avi` files (showing *Unsupported file* or green/black flickering). Reverse-engineering the device's built-in camera output revealed that its hardware decoder strictly requires:

* **Container:** `.avi`
* **Video:** `H.264` (Constrained Baseline, Level 4.0), **All-Intra (`GOP=1`)**, `1280x720`, `30 fps`
* **Audio:** `PCM signed 16-bit little-endian` (`pcm_s16le`), `16000 Hz`, `Mono`

This tool automates the conversion with a real-time progress bar, custom save location/filename dialog, and supports **English** (default) and **Hungarian** UI languages.

---

## Installation

### Windows (1-Click Installer)
1. Download the repository (`Code` -> `Download ZIP`) and extract it.
2. Double-click **`Installer.bat`**.
   * Automatically checks and installs **Python** and **FFmpeg** via `winget` if missing.
   * Creates an **`A30 Video Converter`** shortcut on your Desktop.
3. Double-click the Desktop icon (or drag & drop video files directly onto it).

### macOS
1. Open **Terminal**, download or clone this repository, and run the installer script:
   ```bash
   chmod +x install_mac.sh
   ./install_mac.sh
   ```
   * Installs **FFmpeg** via Homebrew if missing.
   * Creates **`A30 Video Converter.app`** on your Desktop (uses Apple's hardware-accelerated `h264_videotoolbox` encoder).
2. Double-click **`A30 Video Converter.app`** (or drag & drop video files onto it).

> **Note for macOS Users:** When copying `.avi` files to the player from macOS, Finder creates hidden `._filename.avi` metadata files that can cause playback errors on the device. Run `dot_clean /Volumes/YOUR_PLAYER_NAME` in Terminal before ejecting.

````

---

## 5. `.gitignore`

```gitignore
.DS_Store
__pycache__/
*.py[cod]
*.avi
*.mp4

```
