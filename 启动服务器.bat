@echo off
cd /d "%~dp0"

echo Starting VideoTrans Servers...
echo.

echo [1/2] Starting Update Server on port 8080...
if exist "update_server.py" (
    start "VideoTrans-UpdateServer" cmd /c "python update_server.py"
    timeout /t 2 /nobreak >nul
    echo Update Server started.
) else (
    echo Warning: update_server.py not found, skipping...
)

echo.
echo [2/2] Starting Auth Server on port 5000...
if exist "deployment\server\app_local.py" (
    start "VideoTrans-AuthServer" cmd /c "python deployment\server\app_local.py"
    timeout /t 2 /nobreak >nul
    echo Auth Server started.
) else (
    echo Warning: auth server not found, skipping...
)

echo.
echo All available servers have been started!
echo You can now run the main program.
echo.
echo Press any key to close this window...
pause >nul
exit /b 0