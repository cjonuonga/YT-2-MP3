# YT-2-MP3
A desktop GUI app that converts YouTube videos to MP3 audio files and saves them to a folder you choose.

Paste a link, pick a folder with **Browse...** (defaults to `Downloads`, and the app remembers your last choice), and press **Download**.

## Option A: Share a ready-made Mac app (easiest for the other person)

You build it once on your Mac, then send them the app.

1. Install Python from https://www.python.org/downloads/macos/ (this version includes the Tk GUI library).
2. In Terminal, in this folder, run:
   ```bash
   bash build_mac.sh
   ```
3. Zip the app:
   ```bash
   cd dist && ditto -c -k --keepParent "yt 2 mp3.app" yt2mp3.zip
   ```
4. Send `yt2mp3.zip` (AirDrop, Google Drive, etc.).

The app includes its own copy of ffmpeg, so the other person doesn't need to install anything.

**First launch on their Mac:** the app isn't signed by Apple, so macOS will block a plain double-click. They should **right-click the app, choose Open, then click Open** (or go to System Settings → Privacy & Security → "Open Anyway"). After that it opens normally.

Notes:
- Build on the same kind of Mac as theirs if you can: an app built on an Apple Silicon (M1/M2/M3…) Mac won't run on an older Intel Mac, and vice versa.
- If downloads start failing months later, YouTube has probably changed something: rebuild with `bash build_mac.sh` to pick up the newest `yt-dlp`.

## Option B: Run the script directly

1. Install Python from https://www.python.org/downloads/macos/
2. In Terminal, in this folder:
   ```bash
   pip3 install -r requirements.txt
   ```
   ```bash
   python3 ytmp3.py
   ```
