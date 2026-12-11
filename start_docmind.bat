@echo off
SETLOCAL ENABLEDELAYEDEXPANSION

SET "ROOT_DIR=%~dp0"
SET "FRONTEND_BUILD_DIR=%ROOT_DIR%build"
SET "PYTHONPATH=%ROOT_DIR%backend;%PYTHONPATH%"
IF "%WEBUI_NAME%"=="" SET "WEBUI_NAME=DocMind"

cd /d "%ROOT_DIR%backend" || exit /b

call start_windows.bat
