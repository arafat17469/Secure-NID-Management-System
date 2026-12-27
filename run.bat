@echo off
setlocal
cd /d "%~dp0"
if not defined MSYS2_ROOT set "MSYS2_ROOT=C:\msys64"
if not exist "%MSYS2_ROOT%\usr\bin\bash.exe" (
    echo MSYS2 not found. Set MSYS2_ROOT or see docs\Legacy-Desktop.md.
    exit /b 1
)
set "MSYSTEM=UCRT64"
set "CHERE_INVOKING=1"
set "mode="
if /i "%~1"=="--check" set "mode=--check"
"%MSYS2_ROOT%\usr\bin\bash.exe" -lc "bash ./run.sh %mode%"
exit /b %errorlevel%
