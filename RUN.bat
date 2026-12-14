@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title GemachStation

if not exist ".venv\Scripts\python.exe" (
  echo סביבת התוכנה עדיין לא הותקנה.
  echo מפעיל את ההתקנה...
  call INSTALL.bat
  if errorlevel 1 exit /b 1
)

".venv\Scripts\python.exe" gemach.py
if errorlevel 1 (
  echo.
  echo התוכנה הסתיימה עם שגיאה. אפשר לצלם את ההודעה ולשלוח לבדיקה.
  pause
)
