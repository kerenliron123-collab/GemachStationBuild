@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title התקנת GemachStation

echo ==========================================
echo        התקנת GemachStation
echo ==========================================
echo.

py -3.12 --version >nul 2>&1
if errorlevel 1 (
  echo לא נמצאה התקנת Python 3.12.
  echo יש להתקין Python 3.12 למערכת Windows x64,
  echo ולסמן בזמן ההתקנה Add Python to PATH.
  echo.
  echo לאחר ההתקנה יש להפעיל שוב את INSTALL.bat.
  echo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo יוצר סביבת Python מבודדת...
  py -3.12 -m venv .venv
  if errorlevel 1 goto :error
)

echo מעדכן pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :error

echo מתקין את ספריות התוכנה...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo ההתקנה הסתיימה בהצלחה.
echo כעת אפשר להפעיל את RUN.bat
echo.
pause
exit /b 0

:error
echo.
echo ההתקנה נכשלה. בדוק את חיבור האינטרנט ונסה שוב.
echo.
pause
exit /b 1
