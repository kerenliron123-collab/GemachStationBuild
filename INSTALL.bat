@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title התקנת GemachStation

echo ==========================================
echo   התקנת GemachStation - Python 64-bit
echo ==========================================
echo.

py -3 --version >nul 2>&1
if errorlevel 1 (
  echo לא נמצאה התקנת Python 3.
  echo יש להתקין Python 64-bit ולהפעיל את INSTALL.bat שוב.
  pause
  exit /b 1
)

py -3 -c "import struct,sys; assert struct.calcsize('P')*8 == 64; print(sys.version)"
if errorlevel 1 (
  echo נדרשת גרסת Python של 64 סיביות.
  pause
  exit /b 1
)

echo.
echo מתקין את כל רכיבי התוכנה, כולל Qt WebEngine...
echo.

py -3 -m pip install --user --upgrade pip
if errorlevel 1 goto :error
py -3 -m pip install --user -r requirements.txt
if errorlevel 1 goto :error

echo.
echo בודק את רכיבי הדפדפן...
py -3 -c "import os; from PySide6.QtCore import QLibraryInfo; from PySide6.QtWebEngineWidgets import QWebEngineView; p=QLibraryInfo.path(QLibraryInfo.LibraryPath.LibraryExecutablesPath); f=os.path.join(p,'QtWebEngineProcess.exe'); print('QtWebEngineProcess:',f); assert os.path.isfile(f), 'QtWebEngineProcess.exe is missing'; print('QT WEBENGINE READY')"
if errorlevel 1 goto :error

echo.
echo ההתקנה והבדיקה הסתיימו בהצלחה.
echo כעת אפשר לפתוח את RUN.bat.
echo.
pause
exit /b 0

:error
echo.
echo ההתקנה או בדיקת רכיבי הדפדפן נכשלה.
echo צלם את ההודעה שמופיעה ושלח אותה לבדיקה.
echo.
pause
exit /b 1
