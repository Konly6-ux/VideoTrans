@echo off
cd /d "%~dp0"

echo Starting VideoTrans Main Program...
echo.

if exist "sp.py" (
    python sp.py
    if errorlevel 1 (
        echo.
        echo Program exited with error. Press any key to continue...
        pause >nul
    )
) else (
    echo Error: sp.py not found!
    echo Please make sure sp.py exists in current directory.
    pause
)

exit /b 0