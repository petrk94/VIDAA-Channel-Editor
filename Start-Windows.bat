@echo off
setlocal
cd /d "%~dp0"
if exist "portable\VIDAA-Channel-Editor.exe" (
  "portable\VIDAA-Channel-Editor.exe" %*
  goto done
)
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0launchers\start-windows.ps1" %*
:done
if errorlevel 1 (
  echo.
  echo Start failed. See START-HERE.md / START-HIER.md.
  pause
  exit /b 1
)
