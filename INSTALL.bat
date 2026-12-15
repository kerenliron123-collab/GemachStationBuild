@echo off
setlocal
cd /d "%~dp0"
title GemachStation Installer

echo ==========================================
echo       GEMACHSTATION INSTALLER
echo ==========================================
echo.

where py >nul 2>&1
if errorlevel 1 goto NO_PYTHON

if not exist "requirements.txt" goto NO_REQUIREMENTS

py -3 -c "import struct,sys; print(sys.version); assert struct.calcsize('P')*8 == 64, 'Python must be 64-bit'"
if errorlevel 1 goto PYTHON_ERROR

echo.
echo Installing required Python packages...
py -3 -m pip install --user --upgrade pip
if errorlevel 1 goto INSTALL_ERROR

py -3 -m pip install --user -r requirements.txt
if errorlevel 1 goto INSTALL_ERROR

echo.
echo Checking browser components...
py -3 -c "import os; from PySide6.QtCore import QLibraryInfo; from PySide6.QtWebEngineWidgets import QWebEngineView; p=QLibraryInfo.path(QLibraryInfo.LibraryPath.LibraryExecutablesPath); f=os.path.join(p,'QtWebEngineProcess.exe'); print(f); assert os.path.isfile(f), 'QtWebEngineProcess.exe is missing'; print('QT WEBENGINE READY')"
if errorlevel 1 goto INSTALL_ERROR

echo.
echo INSTALLATION COMPLETED SUCCESSFULLY.
echo You can now run RUN.bat.
echo.
pause
exit /b 0

:NO_PYTHON
echo Python Launcher was not found.
echo Install Python 3 64-bit from python.org and try again.
pause
exit /b 1

:NO_REQUIREMENTS
echo requirements.txt was not found in this folder.
echo Keep INSTALL.bat and requirements.txt together.
pause
exit /b 1

:PYTHON_ERROR
echo Python check failed. A 64-bit Python 3 installation is required.
pause
exit /b 1

:INSTALL_ERROR
echo Installation or browser component check failed.
echo Please send a screenshot of this window.
pause
exit /b 1
