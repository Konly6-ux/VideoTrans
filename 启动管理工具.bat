@echo off
cd /d "%~dp0"

echo Starting VideoTrans Admin Tool...
echo.

if exist "admin_tools_gui.py" (
    python admin_tools_gui.py
    if errorlevel 1 (
        echo.
        echo Program exited with error. Press any key to continue...
        pause >nul
    )
) else (
    echo Error: admin_tools_gui.py not found!
    echo Please make sure admin_tools_gui.py exists in current directory.
    pause
)

exit /b 0