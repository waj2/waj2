@echo off
REM ============================================================
REM  VB Quick Menu - Windows build script
REM  Requires: Python 3.10+ (64-bit) on PATH
REM ============================================================

setlocal
cd /d "%~dp0\.."

echo.
echo [1/4] Creating virtual environment (if needed) ...
if not exist ".venv" (
    python -m venv .venv || goto :fail
)
call .venv\Scripts\activate.bat || goto :fail

echo.
echo [2/4] Installing dependencies ...
pip install --upgrade pip >nul
pip install -r requirements.txt || goto :fail

echo.
echo [3/4] Regenerating app icon ...
python build_tools\make_icon.py || goto :fail

echo.
echo [4/4] Building EXE with PyInstaller ...
pyinstaller build_tools\vbquickmenu.spec --clean --noconfirm || goto :fail

echo.
echo ========================================================
echo  Build finished. Output:  dist\VBQuickMenu.exe
echo ========================================================
echo.
echo Next: (optional) build the installer with Inno Setup:
echo   iscc build_tools\installer.iss
echo.
exit /b 0

:fail
echo.
echo Build FAILED. See errors above.
exit /b 1
