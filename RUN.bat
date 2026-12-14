@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title GemachStation - Python 3.15

py -3.15 --version >nul 2>&1
if errorlevel 1 (
  echo Python 3.15 לא נמצא.
  echo יש להתקין Python 3.15 בגרסת 64 סיביות.
  pause
  exit /b 1
)

if not exist "gemach.py" (
  echo הקובץ gemach.py לא נמצא בתיקייה.
  pause
  exit /b 1
)

if not exist "gemach_browser_qt.py" (
  echo קובץ מנוע הדפדפן gemach_browser_qt.py חסר.
  pause
  exit /b 1
)

py -3.15 gemach.py
if errorlevel 1 (
  echo.
  echo התוכנה הסתיימה עם שגיאה.
  echo אפשר לצלם את ההודעה ולשלוח לבדיקה.
  pause
)
