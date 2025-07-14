#!/bin/bash
cd "$(dirname "$0")/.."

echo "========================================"
echo "    🎬 Mimi定制版1.0 正在启动..."
echo "========================================"
echo

# 检查核心文件
if [ ! -f "core/sp.py" ]; then
    echo "❌ 程序文件缺失！"
    exit 1
fi

# 启动程序
python3 core/sp.py

if [ $? -ne 0 ]; then
    echo
    echo "❌ 程序运行出错！"
    echo "请查看错误信息或运行诊断工具"
    read -p "按回车键退出..."
fi
