@echo off
REM Windows launcher for nid_system (requires MSYS2/MinGW or Visual Studio toolchain)
cd /d "%~dp0"

if not exist nid_system.exe (
  echo Building nid_system.exe...
  if exist "%ProgramFiles%\msys64\usr\bin\pkg-config.exe" (
    pkg-config --cflags --libs gtk+-3.0 >nul 2>&1
  )
  gcc nid_system.c -o nid_system.exe -lgtk-3 -lsqlite3 -lssl -lcrypto -lqrencode
  if errorlevel 1 (
    echo Build failed. Install MSYS2 and packages: mingw-w64-x86_64-gtk3, mingw-w64-x86_64-openssl, mingw-w64-x86_64-sqlite3, mingw-w64-x86_64-libqrencode
    pause
    exit /b 1
  )
)

nid_system.exe
pause
