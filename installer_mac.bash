#!/bin/bash
set -e
echo "Installing XYL-MP3-A30 Video Converter for macOS..."

if ! command -v brew &> /dev/null; then
    echo "Homebrew not found. Please install Homebrew first from https://brew.sh"
    exit 1
fi

if ! command -v ffmpeg &> /dev/null; then
    echo "Installing FFmpeg..."
    brew install ffmpeg
fi

if ! /opt/homebrew/bin/python3 -c "import tkinter" &> /dev/null; then
    echo "Installing Python & Tkinter..."
    brew install python python-tk
fi

PYTHON_BIN="/opt/homebrew/bin/python3"
[ ! -f "$PYTHON_BIN" ] && PYTHON_BIN="/usr/local/bin/python3"

INSTALL_DIR="$HOME/Applications/A30VideoConverter"
mkdir -p "$INSTALL_DIR"
cp "$(dirname "$0")/a30_video_converter.py" "$INSTALL_DIR/a30_video_converter.py"
cp "$(dirname "$0")/assets/player_thumb.png" "$INSTALL_DIR/player_thumb.png"

osacompile -o "/Applications/A30 Video Converter.app" -e "
on open droppedItems
    set argList to \"\"
    repeat with itemRef in droppedItems
        set argList to argList & \" \" & quoted form of (POSIX path of itemRef)
    end repeat
    do shell script \"$PYTHON_BIN '$INSTALL_DIR/a30_video_converter.py'\" & argList & \" > /dev/null 2>&1 &\"
end open

on run
    do shell script \"$PYTHON_BIN '$INSTALL_DIR/a30_video_converter.py' > /dev/null 2>&1 &\"
end run
"

echo "Done! 'A30 Video Converter.app' has been installed into /Applications."
