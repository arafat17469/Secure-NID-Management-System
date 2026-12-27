@echo off
cd /d "%~dp0"
rem Use MSYS2 MinGW with bash and pkg-config on PATH.
bash ./run.sh
exit /b %errorlevel%
