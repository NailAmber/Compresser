# FFmpeg Size Compressor (GUI)

A simple desktop GUI tool that compresses:

- **Video** from most popular formats to a target size in **MP4**.
- **Image** from most popular formats to a target size in **JPG**.

It uses `ffmpeg`/`ffprobe` under the hood.

## Why Python?

For a small cross-platform GUI app, Python + Tkinter is a practical choice:
- Tkinter ships with Python (no extra GUI package needed).
- Calling ffmpeg from Python is straightforward.
- Easy to run on Windows/macOS/Linux.

---

## How to run the app

### 1) Install requirements

- Python 3.10+
- `ffmpeg` and `ffprobe` available in PATH

Check ffmpeg install:

```bash
ffmpeg -version
ffprobe -version
```

### 2) Start the GUI

From this project folder:

```bash
python3 app.py
```

On Windows (if `python3` is not recognized), use:

```bat
python app.py
```

### 3) Use the GUI

1. Pick **Mode**: `video` or `image`.
2. Choose input file.
3. Enter target size in MB.
4. Pick output file.
5. Click **Start compression**.

---

## Can I make an `.exe` file?

Yes. The easiest way is **PyInstaller**.

### Build steps (Windows)

From the project folder:

```bat
py -m pip install --upgrade pip
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --onefile --windowed --name FFmpegCompressor app.py
```

Your executable will be created at:

- `dist\FFmpegCompressor.exe`

### Important note about ffmpeg with `.exe`

The app still needs `ffmpeg.exe` and `ffprobe.exe` available at runtime.
You have two common options:

1. Install ffmpeg system-wide and add it to PATH.
2. Put `ffmpeg.exe` and `ffprobe.exe` next to your app and adjust PATH before launching.

---

## Notes

- Video mode always outputs `.mp4` using H.264 + AAC.
- Image mode always outputs `.jpg`.
- Exact target size is approximate (especially for video), but the app tries to stay close.
