@echo off
REM --- Tiny Rogue launcher (DEBUG) ---
REM Keeps the console open to show any errors.
cd /d "%~dp0"
py -m pgzero main2.py
echo.
echo [Pressione qualquer tecla para fechar]
pause >nul
