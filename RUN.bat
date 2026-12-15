@echo off
setlocal
cd /d "%~dp0"
title GemachStation

where py >nul 2>&1
if errorlevel 1 goto NO_PYTHON

if not exist "gemach_single.py" goto NO_APP

py -3 "gemach_single.py"
set APP_EXIT=%ERRORLEVEL%
if not "%APP_EXIT%"=="0" (
  echo.
  echo GemachStation stopped with an error. Exit code: %APP_EXIT%
  pause
)
exit /b %APP_EXIT%

:NO_PYTHON
echo Python launcher was not found.
echo Install Python 3 x64, then run INSTALL.bat.
pause
exit /b 1

:NO_APP
echo gemach_single.py was not found in this folder.
echo Keep RUN.bat and gemach_single.py in the same folder.
pause
exit /b 1
