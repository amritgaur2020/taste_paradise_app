@echo off
echo Fixing permission issues and rebuilding...

echo Step 1: Killing all related processes...
taskkill /f /im server.exe 2>nul
taskkill /f /im python.exe 2>nul
taskkill /f /im electron.exe 2>nul

echo Step 2: Cleaning locked directories...
rmdir /s /q desktop-app\backend-dist 2>nul
rmdir /s /q desktop-app\build 2>nul

echo Step 3: Waiting for cleanup...
timeout /t 3

echo Step 4: Building everything fresh...
call BUILD-DESKTOP.bat

pause