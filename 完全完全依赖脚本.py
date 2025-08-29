#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 依赖安装脚本
与当前开发环境状态完全一致
"""

import subprocess
import sys
import os
import platform
import time
from datetime import datetime

# 统一 UTF-8 输出，减少控制台乱码
os.environ.setdefault("PYTHONUTF8", "1")

def get_current_dependencies():
    """获取当前环境的依赖列表"""
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "list", "--format=freeze"], 
                              capture_output=True, text=True, check=True)
        packages = result.stdout.strip().split('\n')
        return [pkg for pkg in packages if pkg]
    except Exception as e:
        print(f"❌ 获取依赖列表失败: {e}")
        return []

def _run(cmd, check=True, capture=True):
    """子进程执行助手。"""
    return subprocess.run(
        cmd,
        check=check,
        capture_output=capture,
        text=True
    )

def install_one(dep: str, idx: int, total: int, extra_index: str | None = None, max_retries: int = 3) -> bool:
    """安装单个依赖，带重试与进度输出。"""
    prefix = f"[{idx}/{total}]"
    start = time.time()
    print(f"{prefix} 📦 安装 {dep} ...")

    for attempt in range(1, max_retries + 1):
        try:
            if "+cu" in dep:
                # PyTorch GPU 版本通过官方 CUDA 源安装
                cmd = [
                    sys.executable, "-m", "pip", "install", dep,
                    "--index-url", "https://download.pytorch.org/whl/cu121",
                    "--no-cache-dir", "--force-reinstall"
                ]
            else:
                cmd = [sys.executable, "-m", "pip", "install", dep, "--no-cache-dir", "--force-reinstall"]
                if extra_index:
                    cmd += ["-i", extra_index]

            proc = _run(cmd)
            elapsed = time.time() - start
            print(f"{prefix} ✅ 成功 {dep} （{elapsed:.1f}s）")
            return True
        except subprocess.CalledProcessError as e:
            # 显示尾部错误摘要
            err_tail = (e.stderr or "").splitlines()[-10:]
            print(f"{prefix} ⚠️ 第 {attempt}/{max_retries} 次失败: {dep}")
            if err_tail:
                print("── 错误摘要 ──")
                for line in err_tail:
                    print(line)
                print("────────────")
            if attempt < max_retries:
                time.sleep(min(5 * attempt, 15))
            else:
                elapsed = time.time() - start
                print(f"{prefix} ❌ 放弃 {dep} （累计 {elapsed:.1f}s）")
                return False

def print_header():
    print("================ 依赖安装开始 ================")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python: {sys.version.split()[0]}  路径: {sys.executable}")
    print(f"平台: {platform.system()} {platform.release()}")
    print("=============================================")

def install_dependencies():
    """安装所有依赖"""
    print_header()
    t0 = time.time()
    
    # 核心依赖 - 与当前环境完全一致
    core_deps = [
        "PySide6==6.6.1",
        "PyQt5==5.15.10",
        "requests==2.31.0",
        "pymysql==1.1.0",
        "edge-tts==6.1.9",
        "pydub==0.25.1",
        "whisper==1.1.10",
        "faster-whisper==0.10.0",
        "openai==1.3.7",
        "transformers==4.35.2",
        "tokenizers==0.15.0",
        "librosa==0.10.1",
        "soundfile==0.12.1",
        "scipy==1.11.4",
        "numpy==1.26.4",
        "psutil==5.9.6",
        "torch==2.1.0+cu121",
        "torchvision==0.16.0+cu121",
        "torchaudio==2.1.0+cu121"
    ]
    
    # 构建工具
    build_deps = [
        "pyinstaller==6.2.0"
    ]
    
    print("📦 安装核心依赖...")
    ok = []
    fail = []
    total = len(core_deps)
    mirror = os.environ.get("PIP_INDEX_URL") or "https://pypi.tuna.tsinghua.edu.cn/simple"
    for i, dep in enumerate(core_deps, start=1):
        if install_one(dep, i, total, extra_index=mirror):
            ok.append(dep)
        else:
            fail.append(dep)
    
    print("\n🔨 安装构建工具...")
    total_build = len(build_deps)
    for i, dep in enumerate(build_deps, start=1):
        if install_one(dep, i, total_build, extra_index=mirror):
            ok.append(dep)
        else:
            fail.append(dep)
    
    print("\n🔍 验证安装结果...")
    current_deps = get_current_dependencies()
    print(f"📊 当前环境共有 {len(current_deps)} 个包")
    if fail:
        print("\n❗ 安装失败的包（可手动重试，或检查网络/源/系统依赖）：")
        for d in fail:
            print(f" - {d}")
    if ok:
        print("\n✅ 成功安装的包：")
        for d in ok:
            print(f" - {d}")

    elapsed = time.time() - t0
    print(f"\n⏱️ 总耗时: {elapsed:.1f}s")
    print("\n🎉 依赖安装流程结束")
    if any("+cu" in d for d in fail):
        print("💡 提示：如 GPU 版本安装失败，可尝试 CPU 版本（移除 +cu 后缀）或检查 CUDA 对应版本。")

if __name__ == "__main__":
    install_dependencies() 