@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title התקנת GemachStation לבדיקה באמצעות Python 3.15

echo ==========================================
echo   התקנת GemachStation - Python 3.15
echo ==========================================
echo.

py -3.15 --version >nul 2>&1
if errorlevel 1 (
  echo לא נמצאה התקנת Python 3.15.
  echo יש להתקין Python 3.15 בגרסת 64 סיביות.
  echo.
  pause
  exit /b 1
)

py -3.15 -c "import struct,sys; assert struct.calcsize('P')*8 == 64; print(sys.version)"
if errorlevel 1 (
  echo נדרשת גרסת Python של 64 סיביות.
  pause
  exit /b 1
)

echo.
echo מתקין את הספריות החסרות עבור Python 3.15...
echo ספריות שכבר התקנת, כולל Qt WebEngine, לא יותקנו מחדש.
echo.
py -3.15 -m pip install --user -r requirements.txt
if errorlevel 1 goto :error

echo.
echo בודק שמנוע הדפדפן נטען...
py -3.15 -c "from PySide6.QtWebEngineWidgets import QWebEngineView; print('QT WEBENGINE READY')"
if errorlevel 1 goto :error

echo.
echo ההתקנה והבדיקה הסתיימו בהצלחה.
echo כעת אפשר להפעיל את RUN.bat.
echo.
pause
exit /b 0

:error
echo.
echo ההתקנה או בדיקת הרכיבים נכשלה.
echo צלם את ההודעה שמופיעה ושלח אותה לבדיקה.
echo.
pause
exit /b 1
