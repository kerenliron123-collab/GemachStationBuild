@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title GemachStation

py -3 --version >nul 2>&1
if errorlevel 1 (
  echo Python 3 לא נמצא.
  echo יש להתקין Python בגרסת 64 סיביות ולהפעיל שוב.
  pause
  exit /b 1
)

if not exist "gemach_single.py" (
  echo הקובץ gemach_single.py לא נמצא בתיקייה.
  pause
  exit /b 1
)

py -3 gemach_single.py
if errorlevel 1 (
  echo.
  echo התוכנה הסתיימה עם שגיאה.
  echo אפשר לצלם את ההודעה ולשלוח לבדיקה.
  pause
)
