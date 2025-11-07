#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速下载并安装 ffprobe.exe
"""

import os
import sys
import urllib.request
import zipfile
import shutil
from pathlib import Path

def download_ffprobe():
    """下载并安装ffprobe"""
    print("=" * 60)
    print("快速下载 FFprobe")
    print("=" * 60)
    print()
    
    # 检查ffmpeg目录
    ffmpeg_dir = Path("ffmpeg")
    if not ffmpeg_dir.exists():
        print("[创建] ffmpeg 目录...")
        ffmpeg_dir.mkdir(exist_ok=True)
    
    # 检查是否已存在
    ffprobe_path = ffmpeg_dir / "ffprobe.exe"
    if ffprobe_path.exists():
        print(f"[✓] ffprobe.exe 已存在: {ffprobe_path}")
        response = input("是否重新下载? (y/n): ")
        if response.lower() != 'y':
            print("[取消] 保持现有文件")
            return True
    
    print()
    print("[下载] 正在下载 FFmpeg 完整包...")
    print("[信息] 这可能需要几分钟，请耐心等待...")
    print()
    
    # FFmpeg下载URL（使用GitHub镜像）
    urls = [
        "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip",
        "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    ]
    
    temp_zip = "ffmpeg_download.zip"
    temp_dir = "ffmpeg_temp"
    
    # 尝试下载
    download_success = False
    for url in urls:
        try:
            print(f"[尝试] {url}")
            
            # 下载文件
            def show_progress(block_num, block_size, total_size):
                downloaded = block_num * block_size
                percent = min(downloaded * 100 / total_size, 100)
                print(f"\r[进度] {percent:.1f}% ({downloaded / 1024 / 1024:.1f} MB / {total_size / 1024 / 1024:.1f} MB)", end='')
            
            urllib.request.urlretrieve(url, temp_zip, show_progress)
            print()
            print("[✓] 下载完成")
            download_success = True
            break
            
        except Exception as e:
            print(f"\n[✗] 下载失败: {e}")
            print("[尝试] 使用下一个镜像...")
            continue
    
    if not download_success:
        print()
        print("[✗] 所有下载源都失败了")
        print()
        print("[手动下载] 请访问以下网址手动下载:")
        print("https://www.gyan.dev/ffmpeg/builds/")
        print()
        print("下载 'ffmpeg-release-essentials.zip'")
        print("解压后将 ffprobe.exe 复制到: D:\\1\\ffmpeg\\")
        return False
    
    # 解压文件
    print()
    print("[解压] 正在解压文件...")
    try:
        with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        print("[✓] 解压完成")
    except Exception as e:
        print(f"[✗] 解压失败: {e}")
        return False
    
    # 查找ffprobe.exe
    print()
    print("[搜索] 正在查找 ffprobe.exe...")
    ffprobe_found = False
    
    for root, dirs, files in os.walk(temp_dir):
        if "ffprobe.exe" in files:
            source = Path(root) / "ffprobe.exe"
            print(f"[✓] 找到: {source}")
            
            # 复制到目标位置
            shutil.copy2(source, ffprobe_path)
            print(f"[✓] 已复制到: {ffprobe_path}")
            ffprobe_found = True
            break
    
    # 清理临时文件
    print()
    print("[清理] 正在清理临时文件...")
    try:
        if os.path.exists(temp_zip):
            os.remove(temp_zip)
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        print("[✓] 清理完成")
    except Exception as e:
        print(f"[!] 清理失败: {e}")
    
    # 验证
    print()
    print("=" * 60)
    print("验证安装")
    print("=" * 60)
    print()
    
    if ffprobe_path.exists():
        print(f"[✓] ffprobe.exe 已安装: {ffprobe_path}")
        print(f"[✓] 文件大小: {ffprobe_path.stat().st_size / 1024 / 1024:.1f} MB")
        
        # 测试运行
        try:
            import subprocess
            result = subprocess.run(
                [str(ffprobe_path), "-version"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            if result.returncode == 0:
                version_line = result.stdout.split('\n')[0]
                print(f"[✓] 版本: {version_line}")
                print()
                print("=" * 60)
                print("安装成功！现在可以正常使用程序了")
                print("=" * 60)
                return True
            else:
                print(f"[!] 运行测试失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"[!] 测试失败: {e}")
            return False
    else:
        print("[✗] ffprobe.exe 未找到")
        return False

if __name__ == "__main__":
    try:
        success = download_ffprobe()
        print()
        input("按回车键退出...")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[取消] 用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n[错误] {e}")
        import traceback
        traceback.print_exc()
        input("按回车键退出...")
        sys.exit(1)
