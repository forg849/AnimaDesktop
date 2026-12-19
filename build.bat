@echo off
setlocal
cd /d "%~dp0\.."
.\.venv\Scripts\pyinstaller --onefile --windowed --name AnimaDesktop .\AnimaDesktop\main.py
if errorlevel 1 (
    echo Build failed.
    exit /b 1
)
echo Build finished.
