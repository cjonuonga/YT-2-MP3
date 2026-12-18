# YT-2-MP3
A desktop GUI app that converts YouTube videos and SoundCloud tracks to MP3 audio files and saves them to a folder you choose.

Paste one or more links (one per line), pick a folder with **Browse...** (defaults to `Downloads`, and the app remembers your last choice), and press **Download**.

## Option A: Share a ready-made Mac app (easiest for the other person)

You build it once on your Mac, then send them the app.

1. Install Python from https://www.python.org/downloads/macos/ (this version includes the Tk GUI library).
2. In Terminal, in this folder, run:
   ```bash
   ARCH=x86_64 bash build_mac.sh   # for an Intel Mac
   ARCH=arm64 bash build_mac.sh    # for an Apple Silicon (M1/M2/M3…) Mac
   ```
   Leave out `ARCH=` to build for your own Mac's chip. Building for Intel on an Apple Silicon Mac works through Rosetta. The script picks a Python that has Tk (Homebrew's `python3` usually doesn't). To choose one yourself: `PYTHON=/path/to/python3 bash build_mac.sh`.
3. Zip the app:
   ```bash
   cd dist/x86_64 && ditto -c -k --keepParent "yt 2 mp3.app" yt2mp3-x86_64.zip
   ```
4. Send the zip (AirDrop, Google Drive, etc.).

The app includes its own copy of ffmpeg, so the other person doesn't need to install anything.

**First launch on their Mac:** the app isn't signed by Apple, so macOS will block a plain double-click. They should **right-click the app, choose Open, then click Open** (or go to System Settings → Privacy & Security → "Open Anyway"). After that it opens normally.

Notes:
- Match the build to their chip (Apple menu → About This Mac: "Chip: Apple M…" means `arm64`, "Processor: Intel…" means `x86_64`). An Intel build also runs on Apple Silicon through Rosetta, but an `arm64` build won't run on Intel. The app needs macOS 10.13 or newer.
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
If you get `No module named '_tkinter'`, your `python3` is probably Homebrew's. Use the python.org one instead (`/usr/local/bin/python3`), or run `brew install python-tk`.
