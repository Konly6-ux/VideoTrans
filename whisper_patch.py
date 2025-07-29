
import os
import sys
from pathlib import Path

def patch_whisper_paths():
    """补丁函数：修复whisper库的资源文件路径"""
    try:
        # 获取基础路径
        if getattr(sys, 'frozen', False):
            base_path = Path(sys._MEIPASS)
        else:
            base_path = Path(__file__).parent
        
        # 查找whisper assets目录
        assets_paths = [
            base_path / "site-packages" / "whisper" / "assets",
            base_path / "whisper" / "assets",
            base_path / "dist" / "site-packages" / "whisper" / "assets",
            base_path / "dist" / "whisper" / "assets"
        ]
        
        for assets_path in assets_paths:
            if assets_path.exists() and (assets_path / "mel_filters.npz").exists():
                # 设置环境变量
                os.environ["WHISPER_ASSETS_PATH"] = str(assets_path)
                print(f"[OK] 设置whisper资源路径: {assets_path}")
                return True
        
        print("[ERROR] 未找到whisper资源文件")
        return False
        
    except Exception as e:
        print(f"[ERROR] 补丁函数执行失败: {e}")
        return False

# 自动执行补丁
if __name__ != "__main__":
    patch_whisper_paths()
