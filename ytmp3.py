"""yt 2 mp3 - a small desktop app that saves YouTube audio as MP3 files."""

import json
import os
import shutil
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from yt_dlp import YoutubeDL

BG = "black"
FG = "orange"
SETTINGS_FILE = Path.home() / ".yt2mp3_settings.json"


def default_folder():
    downloads = Path.home() / "Downloads"
    return str(downloads if downloads.is_dir() else Path.home())


def load_last_folder():
    try:
        folder = json.loads(SETTINGS_FILE.read_text()).get("folder")
        if folder and os.path.isdir(folder):
            return folder
    except (OSError, ValueError):
        pass
    return default_folder()


def save_last_folder(folder):
    try:
        SETTINGS_FILE.write_text(json.dumps({"folder": folder}))
    except OSError:
        pass  # Remembering the folder is a convenience, not a requirement.


def find_ffmpeg():
    """Return a path to ffmpeg: the system one, else the one bundled by imageio-ffmpeg."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    # Apps launched from Finder don't see Homebrew's PATH, so check its usual spots.
    for candidate in ("/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"):
        if os.path.exists(candidate):
            return candidate
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


class App:
    def __init__(self, root):
        self.root = root
        root.title("yt 2 mp3")
        root.configure(bg=BG, padx=15, pady=15)
        root.resizable(False, False)

        tk.Label(root, text="Enter your link below and press the download button",
                 bg=BG, fg=FG).grid(row=0, column=0, columnspan=3, pady=(0, 8))

        tk.Label(root, text="Link:", bg=BG, fg=FG).grid(row=1, column=0, sticky="e")
        self.url = tk.StringVar()
        self.url_entry = tk.Entry(root, textvariable=self.url, width=45)
        self.url_entry.grid(row=1, column=1, columnspan=2, sticky="we", pady=4)
        self.url_entry.focus_set()

        tk.Label(root, text="Save to:", bg=BG, fg=FG).grid(row=2, column=0, sticky="e")
        self.folder = tk.StringVar(value=load_last_folder())
        tk.Entry(root, textvariable=self.folder, width=35).grid(row=2, column=1, sticky="we", pady=4)
        tk.Button(root, text="Browse...", command=self.choose_folder).grid(row=2, column=2, padx=(6, 0))

        self.download_btn = tk.Button(root, text="Download", command=self.start_download)
        self.download_btn.grid(row=3, column=0, columnspan=3, pady=(10, 4))

        self.status = tk.StringVar(value="Ready")
        tk.Label(root, textvariable=self.status, bg=BG, fg=FG, wraplength=420,
                 justify="left").grid(row=4, column=0, columnspan=3, sticky="w")

        root.bind("<Return>", lambda _e: self.start_download())

    def choose_folder(self):
        chosen = filedialog.askdirectory(initialdir=self.folder.get() or default_folder(),
                                         title="Choose where to save MP3s")
        if chosen:
            self.folder.set(chosen)

    def set_status(self, text):
        # Tk widgets must only be touched from the main thread.
        self.root.after(0, self.status.set, text)

    def start_download(self):
        url = self.url.get().strip()
        folder = os.path.expanduser(self.folder.get().strip())

        if not url:
            messagebox.showwarning("yt 2 mp3", "Please paste a YouTube link first.")
            return
        if not os.path.isdir(folder):
            messagebox.showwarning("yt 2 mp3", "That save folder doesn't exist. Use Browse... to pick one.")
            return
        ffmpeg = find_ffmpeg()
        if not ffmpeg:
            messagebox.showerror("yt 2 mp3", "ffmpeg was not found. Install it with:\n\nbrew install ffmpeg")
            return

        save_last_folder(folder)
        self.download_btn.config(state="disabled")
        self.status.set("Starting...")
        threading.Thread(target=self.download, args=(url, folder, ffmpeg), daemon=True).start()

    def progress_hook(self, d):
        if d["status"] == "downloading":
            self.set_status(f"Downloading... {d.get('_percent_str', '').strip()}")
        elif d["status"] == "finished":
            self.set_status("Converting to MP3...")

    def download(self, url, folder, ffmpeg):
        options = {
            "format": "bestaudio/best",
            "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),
            "noplaylist": True,
            "ffmpeg_location": ffmpeg,
            "progress_hooks": [self.progress_hook],
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
            "quiet": True,
            "no_warnings": True,
        }
        try:
            with YoutubeDL(options) as ydl:
                ydl.download([url])
            self.set_status(f"Done! Saved to {folder}")
            self.root.after(0, self.url.set, "")
        except Exception as exc:
            self.set_status(f"Error: {exc}")
        finally:
            self.root.after(0, lambda: self.download_btn.config(state="normal"))


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
