@echo off
setlocal EnableExtensions EnableDelayedExpansion

:: ==========================
:: One-click CUDA + cuDNN installer (Windows 10/11)
:: - Attempts multiple installers (winget > choco > direct download)
:: - Supports proxies via HTTP_PROXY/HTTPS_PROXY envs if set
:: - Offline fallback: if installers/archives exist in .\packages\, use them
:: - Sets PATH and verifies nvcc/nvidia-smi
:: - Copies cuDNN bin/lib/include into CUDA root if available
:: ==========================

:: ---- Elevate to Administrator ----
whoami /groups | find "S-1-5-32-544" >nul 2>&1
if errorlevel 1 (
  echo [INFO] Requesting administrator privileges...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
  exit /b
)

:: ---- Config ----
set "WORK_DIR=%~dp0"
set "PKG_DIR=%WORK_DIR%packages"
set "LOG_DIR=%WORK_DIR%logs"
set "CUDA_TARGET_MAJOR=12"
set "CUDA_TARGET_MINOR=6"
set "CUDA_FULL_VER=%CUDA_TARGET_MAJOR%.%CUDA_TARGET_MINOR%"
set "CUDA_INSTALL_DIR=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v%CUDA_FULL_VER%"

if not exist "%LOG_DIR%" mkdir "%LOG_DIR%" >nul 2>&1
set "LOG_FILE=%LOG_DIR%\cuda_install_%DATE:~0,10%_%TIME:~0,8%.log"
set "LOG_FILE=%LOG_FILE::=-%"
set "LOG_FILE=%LOG_FILE: =_%"

call :log "=== One-click CUDA %CUDA_FULL_VER% + cuDNN installer started ==="

:: ---- Helper: logging ----
:log
  setlocal
  set "ts="
  for /f "tokens=1-3 delims=/:. " %%a in ("%time%") do (
    set "ts=%%a:%%b:%%c"
  )
  echo [!ts!] %~1
  >>"%LOG_FILE%" echo [!ts!] %~1
  endlocal & goto :eof

:: ---- Helper: detect tools ----
where /q curl.exe & set "HAS_CURL=%ERRORLEVEL%"
where /q bitsadmin.exe & set "HAS_BITS=%ERRORLEVEL%"
where /q tar.exe & set "HAS_TAR=%ERRORLEVEL%"
where /q winget.exe & set "HAS_WINGET=%ERRORLEVEL%"
where /q choco.exe & set "HAS_CHOCO=%ERRORLEVEL%"

:: ---- Helper: download (url, outfile) ----
:download
  setlocal
  set "URL=%~1"
  set "OUT=%~2"
  call :log "Downloading: %URL%"

  if %HAS_CURL%==0 (
    curl -L --retry 5 --retry-delay 3 --connect-timeout 20 -o "%OUT%" "%URL%" 2>>"%LOG_FILE%"
    if exist "%OUT%" if not %~z2 == 0 ( endlocal & goto :eof )
  )

  powershell -NoProfile -ExecutionPolicy Bypass -Command "\
    $ErrorActionPreference='Stop';\
    $ProgressPreference='SilentlyContinue';\
    $url='%URL%'; $out='%OUT%';\
    for($i=0;$i -lt 5;$i++){\
      try{ Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing -TimeoutSec 60; if((Get-Item $out).Length -gt 0){ break } }\
      catch{ Start-Sleep -Seconds (3 + $i) }\
    }" 2>>"%LOG_FILE%"
  if exist "%OUT%" if not %~z2 == 0 ( endlocal & goto :eof )

  if %HAS_BITS%==0 (
    bitsadmin /transfer dljob /download /priority FOREGROUND "%URL%" "%OUT%" >>"%LOG_FILE%" 2>&1
  )

  endlocal & goto :eof

:: ---- Step 0: Verify NVIDIA GPU present ----
call :log "Detecting NVIDIA GPU..."
where /q nvidia-smi
if errorlevel 1 (
  call :log "[WARN] nvidia-smi not found in PATH. Trying default driver path..."
  set "NV_SMI=C:\Windows\System32\DriverStore\FileRepository"
  for /f "delims=" %%d in ('dir /b /s "%NV_SMI%\nvidia-smi.exe" 2^>nul ^| sort /r') do (
    set "NVSMI_PATH=%%d"
    break
  )
  if defined NVSMI_PATH (
    call :log "Found nvidia-smi at %NVSMI_PATH%"
  ) else (
    call :log "[ERROR] NVIDIA driver not found. Please install or update NVIDIA driver first."
  )
)

:: ---- Step 1: Check existing CUDA ----
call :log "Checking existing CUDA..."
set "HAS_CUDA=0"
where /q nvcc
if not errorlevel 1 set "HAS_CUDA=1"
if exist "%CUDA_INSTALL_DIR%\bin\nvcc.exe" set "HAS_CUDA=1"

if "%HAS_CUDA%"=="1" (
  call :log "CUDA appears installed (nvcc detected). Skipping toolkit install."
) else (
  call :install_cuda
)

:: ---- Step 2: Install cuDNN if archive present or downloadable ----
call :install_cudnn

:: ---- Step 3: Setup Environment Variables ----
call :setup_env

:: ---- Step 4: Verification ----
call :verify

call :log "=== Completed. ==="
exit /b 0

:: ===============================================
:install_cuda
  call :log "Installing CUDA Toolkit %CUDA_FULL_VER%..."
  if not exist "%PKG_DIR%" mkdir "%PKG_DIR%" >nul 2>&1

  :: Try winget (fast path)
  if %HAS_WINGET%==0 (
    call :log "Trying winget to install NVIDIA CUDA..."
    winget install -e --id NVIDIA.CUDA --accept-package-agreements --accept-source-agreements -h >>"%LOG_FILE%" 2>&1
    if not errorlevel 1 goto :eof
    call :log "[WARN] winget install failed, will try other methods."
  )

  :: Try choco
  if %HAS_CHOCO%==0 (
    call :log "Trying chocolatey to install cuda..."
    choco install cuda -y >>"%LOG_FILE%" 2>&1
    if not errorlevel 1 goto :eof
    call :log "[WARN] choco install failed, will try direct download."
  )

  :: Direct download (multiple candidates)
  set "CAND1=https://developer.download.nvidia.com/compute/cuda/%CUDA_FULL_VER%/local_installers/cuda_%CUDA_FULL_VER%_windows.exe"
  set "CAND2=https://developer.download.nvidia.com/compute/cuda/%CUDA_FULL_VER%/local_installers/cuda_%CUDA_FULL_VER%_windows_network.exe"
  set "CAND3=https://developer.download.nvidia.com/compute/cuda/%CUDA_FULL_VER%/local_installers/cuda_%CUDA_FULL_VER%.*_windows.exe"

  set "CUDA_EXE=%PKG_DIR%\cuda_%CUDA_FULL_VER%.exe"

  if exist "%PKG_DIR%\cuda_installer.exe" set "CUDA_EXE=%PKG_DIR%\cuda_installer.exe"
  if not exist "%CUDA_EXE%" (
    for %%U in ("%CAND1%" "%CAND2%") do (
      call :download %%~U "%CUDA_EXE%"
      if exist "%CUDA_EXE%" if not %~z2 == 0 goto _have_cuda_exe
    )
  )

  if not exist "%CUDA_EXE%" (
    call :log "[WARN] Direct download failed or blocked. Looking for offline package in %PKG_DIR%..."
    for /f "delims=" %%f in ('dir /b "%PKG_DIR%\cuda_*.exe" 2^>nul ^| sort /r') do (
      set "CUDA_EXE=%PKG_DIR%\%%f"
      goto _have_cuda_exe
    )
  )

  if not exist "%CUDA_EXE%" (
    call :log "[ERROR] Could not obtain CUDA installer. Please place the installer under %PKG_DIR% and re-run."
    goto :eof
  )

  :_have_cuda_exe
  call :log "Running CUDA installer silently: %CUDA_EXE%"
  "%CUDA_EXE%" -s -loglevel:6 -noreboot >>"%LOG_FILE%" 2>&1
  if errorlevel 1 (
    call :log "[ERROR] CUDA installer returned an error. Check log: %LOG_FILE%"
  ) else (
    call :log "CUDA installer finished."
  )
  goto :eof

:: ===============================================
:install_cudnn
  call :log "Installing cuDNN (optional if available)..."

  set "CUDNN_ZIP="
  for /f "delims=" %%f in ('dir /b "%PKG_DIR%\cudnn*cuda12*windows*x86_64*.zip" 2^>nul ^| sort /r') do (
    set "CUDNN_ZIP=%PKG_DIR%\%%f"
    goto _have_cudnn_zip
  )

  if not defined CUDNN_ZIP (
    call :log "[INFO] cuDNN archive not found locally. Skipping cuDNN install."
    goto :eof
  )

  :_have_cudnn_zip
  call :log "Found cuDNN archive: %CUDNN_ZIP%"
  set "CUDNN_TMP=%PKG_DIR%\cudnn_tmp"
  if exist "%CUDNN_TMP%" rmdir /s /q "%CUDNN_TMP%" >nul 2>&1
  mkdir "%CUDNN_TMP%" >nul 2>&1

  if %HAS_TAR%==0 (
    tar -xf "%CUDNN_ZIP%" -C "%CUDNN_TMP%" >>"%LOG_FILE%" 2>&1
  ) else (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -Force -Path '%CUDNN_ZIP%' -DestinationPath '%CUDNN_TMP%'" >>"%LOG_FILE%" 2>&1
  )

  if not exist "%CUDA_INSTALL_DIR%" (
    call :log "[WARN] CUDA not found at %CUDA_INSTALL_DIR%. Skipping cuDNN copy."
    goto :eof
  )

  call :log "Copying cuDNN files into CUDA toolkit..."
  xcopy /y /e "%CUDNN_TMP%\**\bin\*.dll" "%CUDA_INSTALL_DIR%\bin\" >>"%LOG_FILE%" 2>&1
  xcopy /y /e "%CUDNN_TMP%\**\lib\*.*"   "%CUDA_INSTALL_DIR%\lib\" >>"%LOG_FILE%" 2>&1
  xcopy /y /e "%CUDNN_TMP%\**\include\*.h*" "%CUDA_INSTALL_DIR%\include\" >>"%LOG_FILE%" 2>&1

  call :log "cuDNN copy completed."
  goto :eof

:: ===============================================
:setup_env
  call :log "Setting environment variables..."
  if exist "%CUDA_INSTALL_DIR%\bin" (
    for /f "tokens=*" %%p in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path ^| find /i "Path"') do set "CURPATH=%%p"
    set "NEED_ADD=1"
    echo %PATH% | find /i "%CUDA_INSTALL_DIR%\bin" >nul || set "NEED_ADD=1"
    if defined NEED_ADD (
      setx /M PATH "%CUDA_INSTALL_DIR%\bin;%CUDA_INSTALL_DIR%\libnvvp;%%PATH%%" >nul 2>&1
      call :log "PATH updated for CUDA."
    )
  )
  goto :eof

:: ===============================================
:verify
  call :log "Verifying CUDA installation..."
  where /q nvcc
  if errorlevel 1 (
    if exist "%CUDA_INSTALL_DIR%\bin\nvcc.exe" (
      call :log "nvcc found in CUDA directory."
    ) else (
      call :log "[ERROR] nvcc not found. CUDA toolkit may not be installed correctly."
    )
  ) else (
    for /f "tokens=*" %%v in ('nvcc -V 2^>^&1 ^| find /i "release"') do call :log "%%v"
  )

  where /q nvidia-smi
  if errorlevel 1 (
    call :log "[WARN] nvidia-smi not in PATH; driver may be missing from PATH but still installed."
  ) else (
    for /f "tokens=*" %%v in ('nvidia-smi ^| find /i "CUDA Version"') do call :log "%%v"
  )
  goto :eof 