@echo off
setlocal

set PLUGIN_NAME=proxy-cropper
set SRC=%~dp0%PLUGIN_NAME%\%PLUGIN_NAME%.py
set DEST=%APPDATA%\GIMP\3.0\plug-ins\%PLUGIN_NAME%

if not exist "%SRC%" (
    echo Error: %SRC% not found.
    exit /b 1
)

if not exist "%DEST%" mkdir "%DEST%"
copy /y "%SRC%" "%DEST%\%PLUGIN_NAME%.py" >nul

echo Installed to: %DEST%\%PLUGIN_NAME%.py
echo Restart GIMP to load the plugin.
