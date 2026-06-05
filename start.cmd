@echo off
chcp 65001 >nul
setlocal

set "ROOT=%~dp0"
cd /d "%ROOT%"

echo.
echo === ICS Report Agent Launcher ===
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%start.ps1"

echo.
echo If the services are ready, visit http://127.0.0.1:5300
echo.
pause
