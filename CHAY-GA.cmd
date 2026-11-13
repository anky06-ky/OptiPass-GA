@echo off
setlocal
title OptiPass GA
pushd "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Khong tim thay Python trong .venv.
    echo Mo terminal tai thu muc du an va chay: python -m venv .venv
    pause
    popd
    exit /b 1
)
".venv\Scripts\python.exe" -m optipass.genetic_algorithm --interactive
set "optipass_exit=%errorlevel%"
echo.
pause
popd
exit /b %optipass_exit%
