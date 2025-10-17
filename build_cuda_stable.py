#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
from pathlib import Path


def ensure_deps():
    print("🔍 检查构建依赖...")
    import importlib
    def ensure(pkg: str, version_spec: str | None = None, module: str | None = None):
        mod = module or pkg.replace('-', '_')
        try:
            m = importlib.import_module(mod)
            if version_spec:
                from packaging.version import Version
                import importlib.metadata as md
                cur = Version(md.version(pkg))
                need = Version(version_spec.split('>=', 1)[1]) if version_spec.startswith('>=') else None
                if need and cur < need:
                    raise RuntimeError(f"{pkg} {cur} < {version_spec}")
            print(f"✅ {pkg} 已安装")
        except Exception:
            spec = pkg + (version_spec or "")
            print(f"⬇️ 安装/升级 {spec} ...")
            subprocess.run([sys.executable, "-m", "pip", "install", spec], check=True)

    ensure("pyinstaller")
    ensure("pyinstaller-hooks-contrib")
    ensure("packaging", ">=24.2")
    # 解决 pydantic 对 typing_extensions 的依赖问题
    ensure("typing_extensions", ">=4.9.0", module="typing_extensions")


def verify_cuda_runtime():
    print("🧪 运行前环境检查: PyTorch/CUDA")
    try:
        import torch
        print(f"📦 torch: {torch.__version__}")
        try:
            cuda_ok = torch.cuda.is_available()
            print(f"🎮 CUDA可用: {cuda_ok}")
            if cuda_ok:
                print(f"   设备数量: {torch.cuda.device_count()}")
        except Exception as e:
            print(f"⚠️ CUDA检查失败: {e}")
    except Exception as e:
        print(f"⚠️ 未检测到 torch: {e}")


def build():
    root = Path(__file__).parent
    entry = root / "sp.py"
    assert entry.exists(), f"入口文件不存在: {entry}"

    ensure_deps()
    verify_cuda_runtime()

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onedir",               # 稳定优先：分目录打包，避免单文件压缩导致的动态库解压加载不及时
        "--noconfirm",
        "--name", "VideoTrans主程序",
        "--runtime-hook", str(root / "hooks" / "pyi_rth_torch_cuda_paths.py"),
        "--add-data", f"{root / 'videotrans'};videotrans",
        "--add-data", f"{root / 'ffmpeg'};ffmpeg",
        "--add-data", f"{root / 'models'};models",
        "--collect-all", "videotrans",  # 仅收集项目自身
        "--hidden-import", "torch",
        "--hidden-import", "torch.nn",
        "--hidden-import", "torch.optim",
        "--hidden-import", "torch.utils",
        "--hidden-import", "torchaudio",
        # 排除不使用且导致扫描缓慢/报错的超大模块树
        "--exclude-module", "torch.utils.tensorboard",
        "--exclude-module", "torch.distributed",
        "--exclude-module", "torch.distributed._shard",
        "--exclude-module", "torch.distributed._sharded_tensor",
        "--exclude-module", "torch.distributed._sharding_spec",
        "--exclude-module", "torch.testing",
        "--exclude-module", "torch._export.db",
        "--exclude-module", "torch.fx.experimental",
        # 项目内可选模块（缺失不影响核心功能）
        "--exclude-module", "videotrans.ui.baidu",
        "--exclude-module", "tensorboard",
        "--exclude-module", "matplotlib.tests",
        "--exclude-module", "numpy.tests",
        "--exclude-module", "scipy.tests",
        "--distpath", "dist_stable",
        "--workpath", "build_stable",
        "--specpath", "build_stable",
        str(entry)
    ]

    print("🔨 执行稳定构建(onedir)...")
    print(" ".join(cmd))
    proc = subprocess.run(cmd)
    if proc.returncode == 0:
        print("✅ 稳定构建成功 -> dist_stable/VideoTrans主程序/")
    else:
        print(f"❌ 稳定构建失败: {proc.returncode}")


if __name__ == "__main__":
    build()


