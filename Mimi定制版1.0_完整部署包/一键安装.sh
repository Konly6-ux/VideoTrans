#!/bin/bash
echo "========================================"
echo "    Mimi定制版1.0 - 智能视频翻译配音工具"
echo "    一键安装程序"
echo "========================================"
echo

echo "[1/4] 检查Python环境..."
python3 scripts/check_environment.py
if [ $? -ne 0 ]; then
    echo "环境检查失败！请安装Python 3.9+"
    exit 1
fi

echo
echo "[2/4] 安装Python依赖..."
python3 -m pip install --upgrade pip
python3 -m pip install -r tools/requirements_deployment.txt
if [ $? -ne 0 ]; then
    echo "依赖安装失败！"
    exit 1
fi

echo
echo "[3/4] 初始化程序配置..."
python3 tools/complete_dependency_installer.py
if [ $? -ne 0 ]; then
    echo "配置初始化失败！"
    exit 1
fi

echo
echo "[4/4] 设置权限..."
chmod +x scripts/启动程序.sh

echo
echo "========================================"
echo "    ✅ 安装完成！"
echo "    "
echo "    启动程序："
echo "    ./scripts/启动程序.sh"
echo "========================================"
echo
