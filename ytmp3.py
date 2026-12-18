"""yt 2 mp3 - a small desktop app that saves YouTube and SoundCloud audio as MP3 files."""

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

        tk.Label(root, text="Paste YouTube or SoundCloud links (one per line), then press Download",
                 bg=BG, fg=FG).grid(row=0, column=0, columnspan=3, pady=(0, 8))

        tk.Label(root, text="Links:", bg=BG, fg=FG).grid(row=1, column=0, sticky="ne", pady=4)
        links_frame = tk.Frame(root, bg=BG)
        links_frame.grid(row=1, column=1, columnspan=2, sticky="we", pady=4)
        self.links = tk.Text(links_frame, width=55, height=8, wrap="none", undo=True)
        scrollbar = tk.Scrollbar(links_frame, command=self.links.yview)
        self.links.configure(yscrollcommand=scrollbar.set)
        self.links.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.links.focus_set()

        tk.Label(root, text="Save to:", bg=BG, fg=FG).grid(row=2, column=0, sticky="e")
        self.folder = tk.StringVar(value=load_last_folder())
        tk.Entry(root, textvariable=self.folder, width=35).grid(row=2, column=1, sticky="we", pady=4)
        tk.Button(root, text="Browse...", command=self.choose_folder).grid(row=2, column=2, padx=(6, 0))

        self.download_btn = tk.Button(root, text="Download", command=self.start_download)
        self.download_btn.grid(row=3, column=0, columnspan=3, pady=(10, 4))

        self.status = tk.StringVar(value="Ready")
        tk.Label(root, textvariable=self.status, bg=BG, fg=FG, wraplength=420,
                 justify="left").grid(row=4, column=0, columnspan=3, sticky="w")

        # Return adds a new line in the links box, so Cmd+Return starts the download.
        root.bind("<Command-Return>", lambda _e: self.start_download())

    def choose_folder(self):
        chosen = filedialog.askdirectory(initialdir=self.folder.get() or default_folder(),
                                         title="Choose where to save MP3s")
        if chosen:
            self.folder.set(chosen)

    def set_status(self, text):
        # Tk widgets must only be touched from the main thread.
        self.root.after(0, self.status.set, text)

    def get_links(self):
        """Links from the box: split on any whitespace, blanks and duplicates dropped."""
        links = []
        for link in self.links.get("1.0", "end").split():
            if link not in links:
                links.append(link)
        return links

    def set_busy(self, busy):
        state = "disabled" if busy else "normal"
        self.download_btn.config(state=state)
        self.links.config(state=state)

    def start_download(self):
        links = self.get_links()
        folder = os.path.expanduser(self.folder.get().strip())

        if not links:
            messagebox.showwarning("yt 2 mp3", "Please paste at least one YouTube or SoundCloud link first.")
            return
        if not os.path.isdir(folder):
            messagebox.showwarning("yt 2 mp3", "That save folder doesn't exist. Use Browse... to pick one.")
            return
        ffmpeg = find_ffmpeg()
        if not ffmpeg:
            messagebox.showerror("yt 2 mp3", "ffmpeg was not found. Install it with:\n\nbrew install ffmpeg")
            return

        save_last_folder(folder)
        self.set_busy(True)
        self.status.set("Starting...")
        threading.Thread(target=self.download_all, args=(links, folder, ffmpeg), daemon=True).start()

    def progress_hook(self, d):
        prefix = f"({self.current} of {self.total}) " if self.total > 1 else ""
        if d["status"] == "downloading":
            self.set_status(f"{prefix}Downloading... {d.get('_percent_str', '').strip()}")
        elif d["status"] == "finished":
            self.set_status(f"{prefix}Converting to MP3...")

    def download_all(self, links, folder, ffmpeg):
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
            "noprogress": True,
        }
        self.total = len(links)
        self.current = 1
        failed = []  # (link, reason)
        try:
            with YoutubeDL(options) as ydl:
                for i, link in enumerate(links, start=1):
                    self.current = i
                    try:
                        ydl.download([link])
                    except Exception as exc:  # Keep going: one bad link shouldn't stop the rest.
                        failed.append((link, short_error(exc)))
        except Exception as exc:
            failed = [(link, short_error(exc)) for link in links[self.current - 1:]]
        finally:
            self.root.after(0, self.finish, links, failed, folder)

    def finish(self, links, failed, folder):
        """Runs on the main thread once every link has been tried."""
        self.set_busy(False)
        done = len(links) - len(failed)
        # Leave only the failed links in the box so they can be retried.
        self.links.delete("1.0", "end")
        self.links.insert("1.0", "\n".join(link for link, _ in failed))
        if not failed:
            self.status.set(f"Done! Saved {done} MP3{'s' if done != 1 else ''} to {folder}")
            return
        self.status.set(f"Saved {done} of {len(links)}. {len(failed)} failed (left in the box to retry).")
        details = "\n\n".join(f"{link}\n{reason}" for link, reason in failed[:10])
        if len(failed) > 10:
            details += f"\n\n...and {len(failed) - 10} more."
        messagebox.showwarning("yt 2 mp3", f"These links didn't download:\n\n{details}")


def short_error(exc):
    """yt-dlp errors are long; keep the readable part."""
    text = str(exc).splitlines()[0] if str(exc) else type(exc).__name__
    text = text.removeprefix("ERROR: ")
    for cut in (" (caused by", "; please report"):
        text = text.split(cut)[0]
    return text[:200]


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
