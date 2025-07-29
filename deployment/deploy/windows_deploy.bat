@echo off
chcp 65001 > nul
title Mimi定制版 - Windows服务器部署脚本
color 0A

echo.
echo =====================================
echo    Mimi定制版 - 服务器部署脚本
echo =====================================
echo.

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] 错误: 请以管理员身份运行此脚本
    pause
    exit /b 1
)

echo [OK] 管理员权限验证通过
echo.

:: 设置变量
set "PROJECT_DIR=%~dp0.."
set "SERVER_DIR=%PROJECT_DIR%\server"
set "PYTHON_EXEC=python"
set "VENV_DIR=%PROJECT_DIR%\venv"
set "SERVICE_NAME=MimiLicenseServer"
set "SERVICE_PORT=5000"

:: 步骤1: 检查Python环境
echo [1/8] 检查Python环境...
%PYTHON_EXEC% --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Python未安装或不在PATH中
    echo [DOWNLOAD] 正在尝试安装Python...
    
    :: 下载并安装Python（可根据需要调整版本）
    powershell -Command "& {Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.6/python-3.11.6-amd64.exe' -OutFile 'python_installer.exe'}"
    if exist "python_installer.exe" (
        echo [CONFIG] 正在安装Python...
        python_installer.exe /quiet InstallAllUsers=1 PrependPath=1
        timeout /t 30 /nobreak >nul
        del "python_installer.exe"
        
        :: 刷新环境变量
        call refreshenv.cmd >nul 2>&1
        
        %PYTHON_EXEC% --version >nul 2>&1
        if %errorLevel% neq 0 (
            echo [ERROR] Python安装失败，请手动安装Python 3.8+
            pause
            exit /b 1
        )
    ) else (
        echo [ERROR] 无法下载Python安装程序
        echo 🔗 请手动下载安装: https://www.python.org/downloads/
        pause
        exit /b 1
    )
)

%PYTHON_EXEC% --version
echo [OK] Python环境就绪

:: 步骤2: 创建虚拟环境
echo.
echo [2/8] 创建Python虚拟环境...
if not exist "%VENV_DIR%" (
    %PYTHON_EXEC% -m venv "%VENV_DIR%"
    if %errorLevel% neq 0 (
        echo [ERROR] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo [OK] 虚拟环境创建成功
) else (
    echo [INFO] 虚拟环境已存在
)

:: 激活虚拟环境
call "%VENV_DIR%\Scripts\activate.bat"

:: 步骤3: 安装依赖包
echo.
echo [3/8] 安装Python依赖包...
pip install --upgrade pip
pip install flask flask-sqlalchemy flask-limiter pymysql cryptography requests gunicorn

if %errorLevel% neq 0 (
    echo [ERROR] 依赖包安装失败
    pause
    exit /b 1
)
echo [OK] 依赖包安装完成

:: 步骤4: 测试数据库连接
echo.
echo [4/8] 测试数据库连接...
%PYTHON_EXEC% -c "
import pymysql
try:
    conn = pymysql.connect(
        host='rm-f8z3k8k041qa2u3mc.mysql.rds.aliyuncs.com',
        user='root',
        password='m18003918041-',
        database='mimi',
        charset='utf8mb4'
    )
    print('[OK] 数据库连接成功')
    conn.close()
except Exception as e:
    print(f'[ERROR] 数据库连接失败: {e}')
    exit(1)
"

if %errorLevel% neq 0 (
    echo [ERROR] 数据库连接测试失败
    echo [CONFIG] 请检查数据库配置和网络连接
    echo 📋 检查项目:
    echo    - RDS实例是否运行
    echo    - 白名单是否包含服务器IP
    echo    - 用户名密码是否正确
    pause
    exit /b 1
)

:: 步骤5: 初始化数据库
echo.
echo [5/8] 初始化数据库表结构...
mysql -h rm-f8z3k8k041qa2u3mc.mysql.rds.aliyuncs.com -u root -pm18003918041- mimi < "%PROJECT_DIR%\database\init.sql"

if %errorLevel% neq 0 (
    echo [WARN] 数据库初始化可能存在问题，请检查
    echo 继续部署...
) else (
    echo [OK] 数据库初始化完成
)

:: 步骤6: 配置防火墙
echo.
echo [6/8] 配置Windows防火墙...
netsh advfirewall firewall add rule name="Mimi License Server" dir=in action=allow protocol=TCP localport=%SERVICE_PORT%
if %errorLevel% equ 0 (
    echo [OK] 防火墙规则添加成功
) else (
    echo [WARN] 防火墙规则添加失败，请手动配置
)

:: 步骤7: 创建Windows服务
echo.
echo [7/8] 创建Windows服务...

:: 创建服务启动脚本
echo @echo off > "%SERVER_DIR%\start_service.bat"
echo cd /d "%SERVER_DIR%" >> "%SERVER_DIR%\start_service.bat"
echo call "%VENV_DIR%\Scripts\activate.bat" >> "%SERVER_DIR%\start_service.bat"
echo python app.py >> "%SERVER_DIR%\start_service.bat"

:: 使用NSSM创建Windows服务（如果可用）
where nssm >nul 2>&1
if %errorLevel% equ 0 (
    echo [CONFIG] 使用NSSM创建Windows服务...
    nssm install %SERVICE_NAME% "%SERVER_DIR%\start_service.bat"
    nssm set %SERVICE_NAME% Description "Mimi定制版授权验证服务"
    nssm set %SERVICE_NAME% Start SERVICE_AUTO_START
    
    echo [OK] Windows服务创建成功
) else (
    echo [WARN] NSSM未安装，创建计划任务代替...
    
    :: 创建计划任务实现开机自启
    schtasks /create /tn "%SERVICE_NAME%" /tr "%SERVER_DIR%\start_service.bat" /sc onstart /ru System /f
    if %errorLevel% equ 0 (
        echo [OK] 计划任务创建成功
    ) else (
        echo [WARN] 计划任务创建失败
    )
)

:: 步骤8: 启动服务
echo.
echo [8/8] 启动服务...

:: 尝试启动Windows服务
where nssm >nul 2>&1
if %errorLevel% equ 0 (
    nssm start %SERVICE_NAME%
    if %errorLevel% equ 0 (
        echo [OK] 服务启动成功
    ) else (
        echo [WARN] 服务启动失败，尝试手动启动...
        goto MANUAL_START
    )
) else (
    :MANUAL_START
    echo [CONFIG] 手动启动服务...
    start /min "" "%SERVER_DIR%\start_service.bat"
    timeout /t 5 /nobreak >nul
)

:: 测试服务
echo.
echo 🧪 测试服务连接...
%PYTHON_EXEC% -c "
import requests
import time
time.sleep(3)
try:
    response = requests.get('http://localhost:%SERVICE_PORT%', timeout=10)
    if response.status_code == 200:
        print('[OK] 服务运行正常')
    else:
        print(f'[WARN] 服务响应异常: {response.status_code}')
except Exception as e:
    print(f'[ERROR] 服务连接失败: {e}')
"

echo.
echo =====================================
echo        [SUCCESS] 部署完成！
echo =====================================
echo.
echo 📋 服务信息:
echo    服务名称: %SERVICE_NAME%
echo    监听端口: %SERVICE_PORT%
echo    服务地址: http://47.120.59.48:%SERVICE_PORT%
echo    管理地址: http://47.120.59.48:%SERVICE_PORT%
echo.
echo [STATS] 管理员操作:
echo    生成卡密: POST /api/v1/license/generate
echo    查看统计: GET /api/v1/stats
echo    管理员令牌: 42068654891
echo.
echo [CONFIG] 管理命令:
if exist "%VENV_DIR%\Scripts\nssm.exe" (
    echo    启动服务: nssm start %SERVICE_NAME%
    echo    停止服务: nssm stop %SERVICE_NAME%
    echo    重启服务: nssm restart %SERVICE_NAME%
    echo    删除服务: nssm remove %SERVICE_NAME% confirm
) else (
    echo    启动服务: schtasks /run /tn "%SERVICE_NAME%"
    echo    停止服务: taskkill /f /im python.exe
)
echo.
echo [NOTE] 注意事项:
echo    1. 请确保阿里云安全组开放了%SERVICE_PORT%端口
echo    2. 如需域名访问，请配置域名解析和SSL证书
echo    3. 建议定期备份数据库数据
echo    4. 生产环境建议使用Nginx反向代理
echo.

:: 询问是否打开管理页面
set /p "open_browser=是否打开管理页面？(Y/N): "
if /i "%open_browser%"=="Y" (
    start http://47.120.59.48:%SERVICE_PORT%
)

echo.
echo [START] 部署脚本执行完成！
echo    如有问题，请检查日志文件或联系技术支持。
echo.
pause 