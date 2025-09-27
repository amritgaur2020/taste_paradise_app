@echo off
echo Building Taste Paradise Desktop Application...

echo Step 1: Building React frontend for desktop...
cd frontend
copy .env.desktop .env
call npm run build
if %errorlevel% neq 0 (
    echo Frontend build failed!
    pause
    exit /b 1
)
cd frontend
call npm run build
if %errorlevel% neq 0 (
    echo Frontend build failed!
    pause
    exit /b 1
)
cd ..

echo Step 2: Copying frontend build to desktop app...
xcopy /E /I /Y frontend\build desktop-app\build

echo Step 3: Building backend executable...
cd "desktop-app"
cd "backend-sqlite"
if not exist "server.py" (
    echo ERROR: server.py not found!
    pause
    exit /b 1
)

echo Found server.py, building executable...
pyinstaller --onefile --console --distpath "../backend-dist" server.py
if %errorlevel% neq 0 (
    echo Backend build failed!
    pause
    exit /b 1
)
cd ".."
cd ".."

echo Step 4: Installing Electron dependencies...
cd "desktop-app"
call npm install
if %errorlevel% neq 0 (
    echo Electron dependencies failed!
    pause
    exit /b 1
)

echo Step 5: Building desktop application...
call npm run build-win
if %errorlevel% neq 0 (
    echo Desktop app build failed!
    pause
    exit /b 1
)

echo.
echo ==========================================
echo   BUILD COMPLETE! 🎉
echo ==========================================
echo.
echo Your installer is ready at:
echo desktop-app\dist\Taste Paradise Setup.exe
echo.
echo Double-click the installer to install your software!
echo.
pause
