import json
import math
import os
import shutil
import subprocess
import tempfile
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


class CompressorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("FFmpeg Size Compressor")
        self.root.geometry("760x520")

        self.mode_var = tk.StringVar(value="video")
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.size_mb_var = tk.StringVar(value="10")
        self.status_var = tk.StringVar(value="Ready")
        self.running = False

        self._build_ui()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(frame, text="Compress to target size with FFmpeg", font=("Arial", 14, "bold"))
        title.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 12))

        ttk.Label(frame, text="Mode").grid(row=1, column=0, sticky="w")
        mode_box = ttk.Combobox(frame, textvariable=self.mode_var, values=["video", "image"], state="readonly", width=20)
        mode_box.grid(row=1, column=1, sticky="w", padx=(0, 10))
        mode_box.bind("<<ComboboxSelected>>", lambda *_: self._suggest_output_path())

        ttk.Label(frame, text="Target size (MB)").grid(row=1, column=2, sticky="w")
        size_entry = ttk.Entry(frame, textvariable=self.size_mb_var, width=12)
        size_entry.grid(row=1, column=3, sticky="w")

        ttk.Label(frame, text="Input file").grid(row=2, column=0, sticky="w", pady=(12, 0))
        input_entry = ttk.Entry(frame, textvariable=self.input_var)
        input_entry.grid(row=2, column=1, columnspan=2, sticky="ew", pady=(12, 0), padx=(0, 8))
        ttk.Button(frame, text="Browse...", command=self._pick_input).grid(row=2, column=3, sticky="ew", pady=(12, 0))

        ttk.Label(frame, text="Output file").grid(row=3, column=0, sticky="w", pady=(12, 0))
        output_entry = ttk.Entry(frame, textvariable=self.output_var)
        output_entry.grid(row=3, column=1, columnspan=2, sticky="ew", pady=(12, 0), padx=(0, 8))
        ttk.Button(frame, text="Save as...", command=self._pick_output).grid(row=3, column=3, sticky="ew", pady=(12, 0))

        self.run_btn = ttk.Button(frame, text="Start compression", command=self._start)
        self.run_btn.grid(row=4, column=0, columnspan=4, sticky="ew", pady=16)

        ttk.Label(frame, text="Log").grid(row=5, column=0, sticky="w")
        self.log = tk.Text(frame, height=16, wrap=tk.WORD)
        self.log.grid(row=6, column=0, columnspan=4, sticky="nsew", pady=(6, 8))

        status = ttk.Label(frame, textvariable=self.status_var)
        status.grid(row=7, column=0, columnspan=4, sticky="w")

        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(2, weight=1)
        frame.rowconfigure(6, weight=1)

    def _pick_input(self) -> None:
        path = filedialog.askopenfilename(title="Choose input file")
        if path:
            self.input_var.set(path)
            self._suggest_output_path()

    def _pick_output(self) -> None:
        mode = self.mode_var.get()
        ext = ".mp4" if mode == "video" else ".jpg"
        path = filedialog.asksaveasfilename(title="Choose output file", defaultextension=ext, filetypes=[(f"{ext.upper()} files", f"*{ext}"), ("All files", "*.*")])
        if path:
            self.output_var.set(path)

    def _suggest_output_path(self) -> None:
        input_path = self.input_var.get().strip()
        if not input_path:
            return
        in_path = Path(input_path)
        if not in_path.exists():
            return
        ext = ".mp4" if self.mode_var.get() == "video" else ".jpg"
        suggested = in_path.with_name(f"{in_path.stem}_compressed{ext}")
        if not self.output_var.get().strip():
            self.output_var.set(str(suggested))

    def _set_running(self, running: bool) -> None:
        self.running = running
        self.run_btn.config(state=tk.DISABLED if running else tk.NORMAL)

    def _append_log(self, line: str) -> None:
        self.log.insert(tk.END, line + "\n")
        self.log.see(tk.END)
        self.root.update_idletasks()

    def _start(self) -> None:
        if self.running:
            return

        if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
            messagebox.showerror("Missing dependency", "ffmpeg and ffprobe must be installed and on PATH.")
            return

        input_path = Path(self.input_var.get().strip())
        output_path = Path(self.output_var.get().strip())
        mode = self.mode_var.get().strip()

        if not input_path.exists():
            messagebox.showerror("Invalid input", "Input file does not exist.")
            return
        if not output_path:
            messagebox.showerror("Invalid output", "Please select output file.")
            return

        try:
            target_mb = float(self.size_mb_var.get().strip())
            if target_mb <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid target", "Target size must be a positive number in MB.")
            return

        self.log.delete("1.0", tk.END)
        self.status_var.set("Running...")
        self._set_running(True)

        thread = threading.Thread(
            target=self._run_compression,
            args=(mode, input_path, output_path, target_mb),
            daemon=True,
        )
        thread.start()

    def _run(self, cmd: list[str]) -> subprocess.CompletedProcess:
        self._append_log("$ " + " ".join(cmd))
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.stdout.strip():
            self._append_log(proc.stdout.strip())
        if proc.stderr.strip():
            self._append_log(proc.stderr.strip())
        return proc

    def _probe_duration(self, file_path: Path) -> float:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(file_path),
        ]
        proc = self._run(cmd)
        if proc.returncode != 0:
            raise RuntimeError("ffprobe failed.")
        data = json.loads(proc.stdout)
        duration = float(data["format"]["duration"])
        if duration <= 0:
            raise RuntimeError("Unable to get media duration.")
        return duration

    def _compress_video(self, input_path: Path, output_path: Path, target_mb: float) -> None:
        duration = self._probe_duration(input_path)
        target_bits = target_mb * 1024 * 1024 * 8

        audio_kbps = 128
        if target_bits / duration / 1000 < 300:
            audio_kbps = 64

        video_kbps = int((target_bits / duration) / 1000 - audio_kbps)
        video_kbps = max(100, video_kbps)

        self._append_log(f"Computed bitrate: video={video_kbps}k audio={audio_kbps}k")

        with tempfile.TemporaryDirectory() as temp_dir:
            passlog = str(Path(temp_dir) / "ffmpeg2pass")

            pass1 = [
                "ffmpeg",
                "-y",
                "-i",
                str(input_path),
                "-c:v",
                "libx264",
                "-b:v",
                f"{video_kbps}k",
                "-pass",
                "1",
                "-passlogfile",
                passlog,
                "-an",
                "-f",
                "mp4",
                os.devnull,
            ]
            p1 = self._run(pass1)
            if p1.returncode != 0:
                raise RuntimeError("Video compression pass 1 failed.")

            pass2 = [
                "ffmpeg",
                "-y",
                "-i",
                str(input_path),
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-b:v",
                f"{video_kbps}k",
                "-maxrate",
                f"{math.ceil(video_kbps * 1.2)}k",
                "-bufsize",
                f"{video_kbps * 2}k",
                "-pass",
                "2",
                "-passlogfile",
                passlog,
                "-c:a",
                "aac",
                "-b:a",
                f"{audio_kbps}k",
                "-movflags",
                "+faststart",
                str(output_path),
            ]
            p2 = self._run(pass2)
            if p2.returncode != 0:
                raise RuntimeError("Video compression pass 2 failed.")

    def _compress_image(self, input_path: Path, output_path: Path, target_mb: float) -> None:
        target_bytes = int(target_mb * 1024 * 1024)
        best_quality = None
        best_size = None

        low, high = 2, 31
        for _ in range(8):
            mid = (low + high) // 2
            quality = max(2, min(31, mid))

            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                str(input_path),
                "-q:v",
                str(quality),
                "-frames:v",
                "1",
                str(output_path),
            ]
            proc = self._run(cmd)
            if proc.returncode != 0:
                raise RuntimeError("Image conversion failed.")

            out_size = output_path.stat().st_size
            self._append_log(f"quality={quality}, output={out_size} bytes")

            if out_size <= target_bytes:
                best_quality = quality
                best_size = out_size
                high = mid - 1
            else:
                low = mid + 1

        if best_quality is None:
            self._append_log("Could not hit target size; writing smallest practical JPG.")
            final_q = 31
        else:
            self._append_log(f"Best quality under target: {best_quality} (size={best_size} bytes)")
            final_q = best_quality

        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(input_path),
            "-q:v",
            str(final_q),
            "-frames:v",
            "1",
            str(output_path),
        ]
        proc = self._run(cmd)
        if proc.returncode != 0:
            raise RuntimeError("Final image write failed.")

    def _run_compression(self, mode: str, input_path: Path, output_path: Path, target_mb: float) -> None:
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)

            if mode == "video":
                if output_path.suffix.lower() != ".mp4":
                    output_path = output_path.with_suffix(".mp4")
                self._compress_video(input_path, output_path, target_mb)
            else:
                if output_path.suffix.lower() not in {".jpg", ".jpeg"}:
                    output_path = output_path.with_suffix(".jpg")
                self._compress_image(input_path, output_path, target_mb)

            final_size_mb = output_path.stat().st_size / (1024 * 1024)
            self.status_var.set(f"Done: {output_path.name} ({final_size_mb:.2f} MB)")
            self._append_log(f"Success! Output: {output_path} ({final_size_mb:.2f} MB)")
        except Exception as exc:
            self.status_var.set("Failed")
            self._append_log(f"ERROR: {exc}")
            messagebox.showerror("Compression failed", str(exc))
        finally:
            self._set_running(False)


def main() -> None:
    root = tk.Tk()
    app = CompressorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
