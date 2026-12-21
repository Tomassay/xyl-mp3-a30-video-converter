# XYL-MP3-A30 Video Converter

<img src="assets/xyl-mp3-a30.jpg" alt="XYL-MP3-A30 MP3/MP4 Player" width="320">


A cross-platform (**macOS** & **Windows**) GUI video converter built specifically for **XYL-MP3-A30** (and compatible `P20` / Bluetooth 5.4 mini MP3/MP4 players).

## Why this tool exists
Compact MP3/MP4 players like the **XYL-MP3-A30** fail to play standard `.mp4`, `.mkv`, or regular `.avi` files (showing *Unsupported file* or green/black flickering). Reverse-engineering the device's built-in camera output revealed that its hardware decoder strictly requires:

* **Container:** `.avi`
* **Video:** `H.264` (Constrained Baseline, Level 4.0), **All-Intra (`GOP=1`)**, `1280x720`, `30 fps`
* **Audio:** `PCM signed 16-bit little-endian` (`pcm_s16le`), `16000 Hz`, `Mono`

This tool automates the conversion with a real-time progress bar, custom save location/filename dialog, and supports **English** (default) and **Hungarian** UI languages.


## Features
- **Automatic 37-minute splitting (`_part1`, `_part2`...):** Works around the player's ~37-minute playback limit on longer movies by splitting output cleanly at keyframes.
- **Optional 90° rotation:** Rotates widescreen videos to fill the vertical screen.
- **Bilingual UI:** English (default) and Hungarian.
- **Hardware-accelerated on macOS:** Uses Apple `h264_videotoolbox` (and `libx264` on Windows).

## Installation

### Windows
1. Download the repository ZIP and extract it.
2. Double-click **`installer.bat`** to install Python, FFmpeg, and create the Applications shortcut.

### macOS
1. Open Terminal in the extracted folder and run:
   ```bash
   chmod +x installer_mac.bash && ./installer_mac.bash
   ```
2. Launch the app from your Applications.

## Screenshot

<img src="assets/macos_ui.png" alt="XYL-MP3-A30 Video Converter UI" width="460">

## Support

If this tool saved you hours of troubleshooting, you can buy me a coffee:

[![Support me on Ko-fi](https://img.shields.io/badge/Support%20me%20on-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/tomassay)
