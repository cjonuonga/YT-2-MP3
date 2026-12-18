#!/bin/bash
# Builds "yt 2 mp3.app" on a Mac. Run from this folder:
#   bash build_mac.sh                 # for this Mac's chip
#   ARCH=x86_64 bash build_mac.sh     # for Intel Macs (works on Apple Silicon via Rosetta)
#   ARCH=arm64 bash build_mac.sh      # for Apple Silicon Macs
set -e

ARCH="${ARCH:-$(uname -m)}"
case "$ARCH" in
  x86_64|arm64) ;;
  *) echo "ARCH must be x86_64 (Intel) or arm64 (Apple Silicon)"; exit 1 ;;
esac
run() { arch -"$ARCH" "$@"; }

# The app needs a Python with Tk. Homebrew's python3 usually lacks it, so prefer
# the python.org install (which is universal, so it can build for either chip).
# Override with:  PYTHON=/path/to/python3 bash build_mac.sh
if [ -z "$PYTHON" ]; then
  for candidate in /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
                   /usr/local/bin/python3 "$(command -v python3)"; do
    if [ -x "$candidate" ] && run "$candidate" -c "import tkinter" 2>/dev/null; then
      PYTHON="$candidate"
      break
    fi
  done
fi
if [ -z "$PYTHON" ]; then
  echo "No Python with Tk that runs as $ARCH was found."
  echo "Install Python from https://www.python.org/downloads/macos/ and try again."
  echo "(Building for Intel on Apple Silicon also needs Rosetta: softwareupdate --install-rosetta)"
  exit 1
fi
echo "Using $PYTHON ($(run "$PYTHON" -c 'import platform, sys; print(sys.version.split()[0], platform.machine())'))"

VENV=".venv-$ARCH"
DIST="dist/$ARCH"
rm -rf "$VENV"
run "$PYTHON" -m venv "$VENV"
run "$VENV/bin/python" -m pip install --upgrade pip
run "$VENV/bin/python" -m pip install -r requirements.txt pyinstaller
run "$VENV/bin/python" -m PyInstaller --noconfirm --windowed --name "yt 2 mp3" \
  --target-arch "$ARCH" \
  --distpath "$DIST" --workpath "build/$ARCH" \
  --collect-all imageio_ffmpeg \
  --collect-all yt_dlp \
  ytmp3.py
echo
echo "Built: $DIST/yt 2 mp3.app  ($ARCH)"
echo "To share it, zip it:  cd $DIST && ditto -c -k --keepParent 'yt 2 mp3.app' yt2mp3-$ARCH.zip"
