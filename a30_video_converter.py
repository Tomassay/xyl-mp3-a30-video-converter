mport os
import platform
import re
import shutil
import subprocess
import sys
import threading
import unicodedata
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

IS_MAC = platform.system() == "Darwin"

TRANSLATIONS = {
    "en": {
        "title": "XYL-MP3-A30 Video Converter",
        "header": "XYL-MP3-A30 – Video Converter",
        "desc": "Select video files (or drag & drop onto the icon).\nThen choose where to save and edit the filename.",
        "select_btn": "Select Video(s)...",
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

def parse_time_to_seconds(t_str):
    parts = t_str.split(":")
    if len(parts) != 3:
        return 0.0
    return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])

class A30ConverterApp:
    def __init__(self, root):
        self.root = root
        self.lang = "en"
        self.os_name = "macOS" if IS_MAC else "Windows"
        self.is_busy = False

        self.root.geometry("520x360")
        self.root.resizable(False, False)

        top_bar = tk.Frame(root, padx=20, pady=8)
        top_bar.pack(fill=tk.X)

        self.lang_var = tk.StringVar(value="English")
        self.lang_menu = ttk.Combobox(
            top_bar,
            textvariable=self.lang_var,
            values=["English", "Magyar"],
            state="readonly",
            width=10
        )
        self.lang_menu.pack(side=tk.RIGHT)
        self.lang_menu.bind("<<ComboboxSelected>>", self.on_language_change)

        self.lang_lbl = tk.Label(top_bar, text=self.t("lang_label"), font=("Arial", 10), fg="#555")
        self.lang_lbl.pack(side=tk.RIGHT, padx=(0, 6))

        frame = tk.Frame(root, padx=24, pady=10)
        frame.pack(fill=tk.BOTH, expand=True)

        self.title_lbl = tk.Label(frame, text=self.t("header"), font=("Arial", 15, "bold"))
        self.title_lbl.pack(pady=(0, 8))

        self.desc_lbl = tk.Label(frame, text=self.t("desc"), justify=tk.CENTER, fg="#444")
        self.desc_lbl.pack(pady=(0, 15))

        self.btn = tk.Button(
            frame,
            text=self.t("select_btn"),
            font=("Arial", 12, "bold"),
            padx=18,
            pady=8,
            command=self.select_files
        )
        self.btn.pack(pady=5)

        self.progress = ttk.Progressbar(frame, mode="determinate", maximum=100, length=430)
        self.progress.pack(pady=(18, 6))

        self.percent_label = tk.Label(frame, text="0%", font=("Arial", 11, "bold"), fg="#333")
        self.percent_label.pack()

        self.status = tk.Label(frame, text=self.t("ready"), fg="#0066cc", font=("Arial", 11), wraplength=450)
        self.status.pack(pady=(8, 0))

        self.apply_language()

        if len(sys.argv) > 1:
            dropped = [f for f in sys.argv[1:] if os.path.isfile(f)]
            if dropped:
                self.root.after(200, lambda: self.prepare_and_start(dropped))

    def t(self, key, **kwargs):
        text = TRANSLATIONS[self.lang][key]
        return text.format(**kwargs) if kwargs else text

    def on_language_change(self, event=None):
        self.lang = "hu" if self.lang_var.get() == "Magyar" else "en"
        self.apply_language()

    def apply_language(self):
        self.root.title(f"{self.t('title')} ({self.os_name})")
        self.lang_lbl.config(text=self.t("lang_label"))
        self.title_lbl.config(text=self.t("header"))
        self.desc_lbl.config(text=self.t("desc"))
        self.btn.config(text=self.t("select_btn"))
        if not self.is_busy and self.progress["value"] == 0:
            self.status.config(text=self.t("ready"), fg="#0066cc")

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
            self.status.config(text=self.t("cancelled"), fg="#666")
            return

        self.is_busy = True
        self.btn.config(state=tk.DISABLED)
        self.progress["value"] = 0
        self.percent_label.config(text="0%")
        threading.Thread(target=self.convert_worker, args=(tasks,), daemon=True).start()

    def build_command(self, ffmpeg_bin, filepath, out_path):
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

        return [
            ffmpeg_bin, "-y", "-i", filepath,
            *video_args,
            "-vf", vf, "-r", "30",
            "-c:a", "pcm_s16le", "-ar", "16000", "-ac", "1",
            out_path
        ]

    def convert_worker(self, tasks):
        ffmpeg_bin = find_ffmpeg()
        total = len(tasks)

        startupinfo = None
        if not IS_MAC:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

        duration_re = re.compile(r"Duration:\s*(\d+:\d+:\d+\.\d+)")
        time_re = re.compile(r"time=(\d+:\d+:\d+\.\d+)")

        for idx, (filepath, out_path) in enumerate(tasks, 1):
            out_name = os.path.basename(out_path)
            self.root.after(0, self.update_progress, 0, self.t("converting", idx=idx, total=total, name=out_name), "#d97706")

            cmd = self.build_command(ffmpeg_bin, filepath, out_path)
            total_duration = 0.0

            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    encoding="utf-8",
                    errors="replace",
                    startupinfo=startupinfo
                )

                for line in proc.stdout:
                    if total_duration == 0.0:
                        m_dur = duration_re.search(line)
                        if m_dur:
                            total_duration = parse_time_to_seconds(m_dur.group(1))

                    m_time = time_re.search(line)
                    if m_time and total_duration > 0:
                        curr = parse_time_to_seconds(m_time.group(1))
                        pct = min(99, int((curr / total_duration) * 100))
                        self.root.after(0, self.update_progress, pct, self.t("converting", idx=idx, total=total, name=out_name), "#d97706")

                proc.wait()
                if proc.returncode != 0:
                    raise RuntimeError("FFmpeg exited with an error.")

            except FileNotFoundError:
                self.root.after(0, self.finish_error, self.t("err_ffmpeg"))
                return
            except Exception as e:
                self.root.after(0, self.finish_error, self.t("err_generic", err=e))
                return

        self.root.after(0, self.finish_success, total)

    def update_progress(self, pct, status_text, color):
        self.progress["value"] = pct
        self.percent_label.config(text=f"{pct}%")
        self.status.config(text=status_text, fg=color)

    def finish_success(self, total):
        self.is_busy = False
        self.progress["value"] = 100
        self.percent_label.config(text="100%")
        self.btn.config(state=tk.NORMAL)
        self.status.config(text=self.t("done_status", total=total), fg="#16a34a")
        messagebox.showinfo(self.t("done_title"), self.t("done_msg"))

    def finish_error(self, err_msg):
        self.is_busy = False
        self.btn.config(state=tk.NORMAL)
        self.status.config(text=err_msg, fg="#dc2626")
        messagebox.showerror(self.t("err_title"), err_msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = A30ConverterApp(root)
    root.mainloop()
