@echo off
setlocal

REM Build one-file Windows executable for FFmpeg Size Compressor
py -m pip install --upgrade pip
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --onefile --windowed --name FFmpegCompressor app.py

echo.
echo Done. Output: dist\FFmpegCompressor.exe
endlocal
