@echo off
REM --- Tiny Rogue launcher (py -m pgzero) ---
REM Put this file in the SAME FOLDER as main2.py

cd /d "%~dp0"

REM Try Python 3.13 first, then fallback generic
py -3.13 -m pgzero main2.py 2>nul || py -m pgzero main2.py
