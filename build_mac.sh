#!/bin/bash
# Builds "yt 2 mp3.app" on a Mac. Run from this folder:  bash build_mac.sh
set -e
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --windowed --name "yt 2 mp3" \
  --collect-all imageio_ffmpeg \
  ytmp3.py
echo
echo "Built: dist/yt 2 mp3.app"
echo "To share it, zip it:  cd dist && ditto -c -k --keepParent 'yt 2 mp3.app' yt2mp3.zip"
