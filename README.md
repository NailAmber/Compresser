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

## Requirements

- Python 3.10+
- `ffmpeg` and `ffprobe` available in PATH

Check ffmpeg install:

```bash
ffmpeg -version
ffprobe -version
```

## Run

```bash
python3 app.py
```

## Usage

1. Pick **Mode**: `video` or `image`.
2. Choose input file.
3. Enter target size in MB.
4. Pick output file.
5. Click **Start compression**.

### Notes

- Video mode always outputs `.mp4` using H.264 + AAC.
- Image mode always outputs `.jpg`.
- Exact target size is approximate (especially for video), but the app tries to stay close.
