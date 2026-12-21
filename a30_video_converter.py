import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import unicodedata
import tkinter as tk
from tkinter import filedialog, messagebox

IS_MAC = platform.system() == "Darwin"
SPLIT_SECONDS = 37 * 60

BG_MAIN = "#1e1e24"
BG_CARD = "#2b2b36"
FG_TEXT = "#f3f4f6"
FG_MUTED = "#b0b5c0"
ACCENT_BLUE = "#3b82f6"
ACCENT_GREEN = "#22c55e"
ACCENT_ORANGE = "#f59e0b"
ACCENT_RED = "#ef4444"

TRANSLATIONS = {
    "en": {
        "title": "XYL-MP3-A30 Video Converter",
        "header": "XYL-MP3-A30 – Video Converter",
        "desc": "Select video files (or drag & drop onto the icon).\nThen choose where to save and edit the filename.",
        "select_btn": "Select Video(s)...",
        "opt_split": "Split into 37-min parts (_part1, _part2...)",
        "opt_rotate": "Rotate 90° for full-screen display",
        "ready": "Ready.",
        "cancelled": "Save cancelled.",
        "dialog_select": "Select videos to convert",
        "dialog_save": "Where to save? ({name})",
        "file_videos": "Video files",
        "file_all": "All files",
        "file_avi": "AVI video (*.avi)",
        "converting": "Converting ({idx}/{total}): {name}...",
        "err_ffmpeg": "Error: FFmpeg is not installed on this computer!",
        "err_generic": "An error occurred: {err}",
        "err_title": "Error",
        "done_status": "Done! ({total} video(s) converted successfully.)",
        "done_title": "Done!",
        "done_msg": "Video conversion completed successfully!",
        "lang_label": "Language:"
    },
    "hu": {
        "title": "XYL-MP3-A30 Videó Konvertáló",
        "header": "XYL-MP3-A30 – Videó Konvertáló",
        "desc": "Válaszd ki a videót (vagy húzd rá az ikonra)!\nEzután megadhatod a mentési helyet és a fájlnevet.",
        "select_btn": "Videó(k) kiválasztása...",
        "opt_split": "Darabolás 37 percenként (_part1, _part2...)",
        "opt_rotate": "Elforgatás 90°-kal (teljes képernyőhöz)",
        "ready": "Készen áll.",
        "cancelled": "Mentés megszakítva.",
        "dialog_select": "Válaszd ki a konvertálandó videót",
        "dialog_save": "Hova mentsük? ({name})",
        "file_videos": "Videófájlok",
        "file_all": "Minden fájl",
        "file_avi": "AVI videó (*.avi)",
        "converting": "Konvertálás ({idx}/{total}): {name}...",
        "err_ffmpeg": "Hiba: Az FFmpeg nincs telepítve a gépen!",
        "err_generic": "Hiba történt: {err}",
        "err_title": "Hiba",
        "done_status": "Kész van! ({total} videó sikeresen konvertálva.)",
        "done_title": "Kész!",
        "done_msg": "A videó konvertálása sikeresen elkészült!",
        "lang_label": "Nyelv:"
    }
}

def find_ffmpeg():
    if IS_MAC and os.path.exists("/opt/homebrew/bin/ffmpeg"):
        return "/opt/homebrew/bin/ffmpeg"
    if IS_MAC and os.path.exists("/usr/local/bin/ffmpeg"):
        return "/usr/local/bin/ffmpeg"
    local_exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg.exe")
    if os.path.exists(local_exe):
        return local_exe
    return shutil.which("ffmpeg") or "ffmpeg"

def clean_filename(name):
    nfkd = unicodedata.normalize('NFKD', name)
    ascii_str = nfkd.encode('ASCII', 'ignore').decode('ASCII')
    cleaned = re.sub(r'[^a-zA-Z0-9_-]', '_', ascii_str)
    return re.sub(r'_+', '_', cleaned).strip('_') or "video"

class A30ConverterApp:
    def __init__(self, root):
        self.root = root
        self.lang = "en"
        self.os_name = "macOS" if IS_MAC else "Windows"
        self.is_busy = False

        self.root.geometry("540x440")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        top_bar = tk.Frame(root, bg=BG_MAIN, padx=20, pady=10)
        top_bar.pack(fill=tk.X)

        self.btn_hu = tk.Button(
            top_bar, text="HU", font=("Arial", 10, "bold"), width=4,
            relief=tk.FLAT, cursor="hand2", command=lambda: self.set_language("hu")
        )
        self.btn_hu.pack(side=tk.RIGHT, padx=(4, 0))

        self.btn_en = tk.Button(
            top_bar, text="EN", font=("Arial", 10, "bold"), width=4,
            relief=tk.FLAT, cursor="hand2", command=lambda: self.set_language("en")
        )
        self.btn_en.pack(side=tk.RIGHT)

        self.lang_lbl = tk.Label(top_bar, text=self.t("lang_label"), font=("Arial", 10), bg=BG_MAIN, fg=FG_MUTED)
        self.lang_lbl.pack(side=tk.RIGHT, padx=(0, 8))

        frame = tk.Frame(root, bg=BG_MAIN, padx=28, pady=6)
        frame.pack(fill=tk.BOTH, expand=True)

        self.title_lbl = tk.Label(frame, text=self.t("header"), font=("Arial", 16, "bold"), bg=BG_MAIN, fg=FG_TEXT)
        self.title_lbl.pack(pady=(0, 8))

        self.desc_lbl = tk.Label(frame, text=self.t("desc"), justify=tk.CENTER, font=("Arial", 11), bg=BG_MAIN, fg=FG_MUTED)
        self.desc_lbl.pack(pady=(0, 14))

        opts_frame = tk.Frame(frame, bg=BG_CARD, padx=16, pady=10)
        opts_frame.pack(fill=tk.X, pady=(0, 14))

        self.split_var = tk.BooleanVar(value=True)
        self.split_chk = tk.Checkbutton(
            opts_frame, text=self.t("opt_split"), variable=self.split_var,
            font=("Arial", 11), bg=BG_CARD, fg=FG_TEXT, selectcolor=BG_MAIN,
            activebackground=BG_CARD, activeforeground=FG_TEXT
        )
        self.split_chk.pack(anchor=tk.W, pady=3)

        self.rotate_var = tk.BooleanVar(value=False)
        self.rotate_chk = tk.Checkbutton(
            opts_frame, text=self.t("opt_rotate"), variable=self.rotate_var,
            font=("Arial", 11), bg=BG_CARD, fg=FG_TEXT, selectcolor=BG_MAIN,
            activebackground=BG_CARD, activeforeground=FG_TEXT
        )
        self.rotate_chk.pack(anchor=tk.W, pady=3)

        self.btn = tk.Button(
            frame, text=self.t("select_btn"), font=("Arial", 12, "bold"),
            bg=ACCENT_BLUE, fg="#ffffff", activebackground="#2563eb", activeforeground="#ffffff",
            relief=tk.FLAT, padx=22, pady=10, cursor="hand2", command=self.select_files
        )
        self.btn.pack(pady=4)

        self.bar_width = 460
        self.bar_height = 18
        self.bar_canvas = tk.Canvas(
            frame, width=self.bar_width, height=self.bar_height,
            bg=BG_CARD, highlightthickness=1, highlightbackground="#3f3f4e"
        )
        self.bar_canvas.pack(pady=(18, 6))
        self.bar_rect = self.bar_canvas.create_rectangle(0, 0, 0, self.bar_height, fill=ACCENT_BLUE, width=0)

        self.percent_label = tk.Label(frame, text="0%", font=("Arial", 12, "bold"), bg=BG_MAIN, fg=FG_TEXT)
        self.percent_label.pack()

        self.status = tk.Label(frame, text=self.t("ready"), fg=ACCENT_BLUE, bg=BG_MAIN, font=("Arial", 11), wraplength=460)
        self.status.pack(pady=(6, 0))

        self.apply_language()

        if len(sys.argv) > 1:
            dropped = [f for f in sys.argv[1:] if os.path.isfile(f)]
            if dropped:
                self.root.after(200, lambda: self.prepare_and_start(dropped))

    def t(self, key, **kwargs):
        text = TRANSLATIONS[self.lang][key]
        return text.format(**kwargs) if kwargs else text

    def set_language(self, lang_code):
        self.lang = lang_code
        self.apply_language()

    def apply_language(self):
        self.root.title(f"{self.t('title')} ({self.os_name})")
        self.lang_lbl.config(text=self.t("lang_label"))
        self.title_lbl.config(text=self.t("header"))
        self.desc_lbl.config(text=self.t("desc"))
        self.split_chk.config(text=self.t("opt_split"))
        self.rotate_chk.config(text=self.t("opt_rotate"))
        self.btn.config(text=self.t("select_btn"))

        if self.lang == "en":
            self.btn_en.config(bg=ACCENT_BLUE, fg="#ffffff")
            self.btn_hu.config(bg=BG_CARD, fg=FG_MUTED)
        else:
            self.btn_hu.config(bg=ACCENT_BLUE, fg="#ffffff")
            self.btn_en.config(bg=BG_CARD, fg=FG_MUTED)

        if not self.is_busy and self.percent_label.cget("text") == "0%":
            self.status.config(text=self.t("ready"), fg=ACCENT_BLUE)

    def set_bar_percent(self, pct, fill_color=ACCENT_BLUE):
        fill_w = int((pct / 100.0) * self.bar_width)
        self.bar_canvas.coords(self.bar_rect, 0, 0, fill_w, self.bar_height)
        self.bar_canvas.itemconfig(self.bar_rect, fill=fill_color)
        self.percent_label.config(text=f"{pct}%")

    def select_files(self):
        files = filedialog.askopenfilenames(
            title=self.t("dialog_select"),
            filetypes=[(self.t("file_videos"), "*.mp4 *.avi *.mov *.mkv *.webm *.m4v"), (self.t("file_all"), "*.*")]
        )
        if files:
            self.prepare_and_start(files)

    def prepare_and_start(self, files):
        tasks = []
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")

        for filepath in files:
            base = os.path.splitext(os.path.basename(filepath))[0]
            default_name = clean_filename(base) + ".avi"

            out_path = filedialog.asksaveasfilename(
                title=self.t("dialog_save", name=os.path.basename(filepath)),
                initialdir=desktop,
                initialfile=default_name,
                defaultextension=".avi",
                filetypes=[(self.t("file_avi"), "*.avi")]
            )
            if out_path:
                tasks.append((filepath, out_path))

        if not tasks:
            self.status.config(text=self.t("cancelled"), fg=FG_MUTED)
            return

        do_split = self.split_var.get()
        do_rotate = self.rotate_var.get()

        self.is_busy = True
        self.btn.config(state=tk.DISABLED, bg="#4b5563")
        self.split_chk.config(state=tk.DISABLED)
        self.rotate_chk.config(state=tk.DISABLED)
        self.set_bar_percent(0, ACCENT_ORANGE)
        threading.Thread(target=self.convert_worker, args=(tasks, do_split, do_rotate), daemon=True).start()

    def get_duration(self, ffmpeg_bin, filepath, startupinfo):
        ffprobe_bin = ffmpeg_bin.replace("ffmpeg", "ffprobe")
        if not os.path.exists(ffprobe_bin):
            ffprobe_bin = shutil.which("ffprobe") or "ffprobe"
        try:
            res = subprocess.run(
                [ffprobe_bin, "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", filepath],
                capture_output=True, text=True, startupinfo=startupinfo
            )
            return float(res.stdout.strip())
        except Exception:
            return 0.0

    def build_command(self, ffmpeg_bin, filepath, out_path, do_rotate, start_sec=None, dur_sec=None):
        if do_rotate:
            vf = "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,transpose=1,scale=1280:720"
        else:
            vf = "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2"

        if IS_MAC:
            video_args = [
                "-c:v", "h264_videotoolbox", "-profile:v", "baseline", "-level:v", "4.0",
                "-pix_fmt", "yuv420p", "-g", "1", "-allow_sw", "0", "-b:v", "3500k"
            ]
        else:
            video_args = [
                "-c:v", "libx264", "-profile:v", "baseline", "-level:v", "4.0",
                "-pix_fmt", "yuv420p", "-g", "1", "-keyint_min", "1", "-bf", "0",
                "-preset", "veryfast", "-b:v", "3500k"
            ]

        cmd = [ffmpeg_bin, "-y"]
        if start_sec is not None:
            cmd.extend(["-ss", str(start_sec)])
        cmd.extend(["-i", filepath])
        if dur_sec is not None:
            cmd.extend(["-t", str(dur_sec)])

        cmd.extend([
            *video_args,
            "-vf", vf, "-r", "30",
            "-c:a", "pcm_s16le", "-ar", "16000", "-ac", "1",
            "-progress", "pipe:1", "-nostats",
            out_path
        ])
        return cmd

    def convert_worker(self, tasks, do_split, do_rotate):
        ffmpeg_bin = find_ffmpeg()
        startupinfo = None
        if not IS_MAC:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

        jobs = []
        for filepath, out_path in tasks:
            dur = self.get_duration(ffmpeg_bin, filepath, startupinfo)
            if do_split and dur > SPLIT_SECONDS:
                out_dir = os.path.dirname(out_path)
                out_base = os.path.splitext(os.path.basename(out_path))[0]
                part_idx = 1
                curr_start = 0.0
                while curr_start < dur:
                    part_out = os.path.join(out_dir, f"{out_base}_part{part_idx}.avi")
                    seg_dur = min(SPLIT_SECONDS, dur - curr_start)
                    jobs.append((filepath, part_out, curr_start, seg_dur))
                    curr_start += SPLIT_SECONDS
                    part_idx += 1
            else:
                jobs.append((filepath, out_path, None, dur))

        total_jobs = len(jobs)

        for idx, (filepath, out_path, start_sec, seg_dur) in enumerate(jobs, 1):
            out_name = os.path.basename(out_path)
            self.root.after(0, self.update_progress, 0, self.t("converting", idx=idx, total=total_jobs, name=out_name), ACCENT_ORANGE)

            cmd = self.build_command(ffmpeg_bin, filepath, out_path, do_rotate, start_sec, seg_dur if start_sec is not None else None)
            target_dur = seg_dur if seg_dur and seg_dur > 0 else 0.0

            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    universal_newlines=True,
                    encoding="utf-8",
                    errors="replace",
                    startupinfo=startupinfo
                )

                for line in proc.stdout:
                    line = line.strip()
                    if line.startswith("out_time_us=") and target_dur > 0:
                        val = line.split("=", 1)[1]
                        if val.isdigit():
                            curr_sec = int(val) / 1_000_000.0
                            pct = min(99, max(0, int((curr_sec / target_dur) * 100)))
                            self.root.after(0, self.update_progress, pct, self.t("converting", idx=idx, total=total_jobs, name=out_name), ACCENT_ORANGE)

                proc.wait()
                if proc.returncode != 0:
                    raise RuntimeError("FFmpeg exited with an error.")

            except FileNotFoundError:
                self.root.after(0, self.finish_error, self.t("err_ffmpeg"))
                return
            except Exception as e:
                self.root.after(0, self.finish_error, self.t("err_generic", err=e))
                return

        self.root.after(0, self.finish_success, total_jobs)

    def update_progress(self, pct, status_text, color):
        self.set_bar_percent(pct, color)
        self.status.config(text=status_text, fg=color)

    def finish_success(self, total):
        self.is_busy = False
        self.set_bar_percent(100, ACCENT_GREEN)
        self.btn.config(state=tk.NORMAL, bg=ACCENT_BLUE)
        self.split_chk.config(state=tk.NORMAL)
        self.rotate_chk.config(state=tk.NORMAL)
        self.status.config(text=self.t("done_status", total=total), fg=ACCENT_GREEN)
        messagebox.showinfo(self.t("done_title"), self.t("done_msg"))

    def finish_error(self, err_msg):
        self.is_busy = False
        self.btn.config(state=tk.NORMAL, bg=ACCENT_BLUE)
        self.split_chk.config(state=tk.NORMAL)
        self.rotate_chk.config(state=tk.NORMAL)
        self.status.config(text=err_msg, fg=ACCENT_RED)
        messagebox.showerror(self.t("err_title"), err_msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = A30ConverterApp(root)
    root.mainloop()
