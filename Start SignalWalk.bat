@echo off
cd /d "%~dp0"
title SignalWalk
echo Starting SignalWalk...
python server.py
if errorlevel 1 (
  echo.
  echo SignalWalk could not start. See the message above.
  echo If Python is missing, install it from https://www.python.org/downloads/
  pause
)
