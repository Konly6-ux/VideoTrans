#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 自动修复工具
当检测到 Edge TTS 403 错误时，自动更新到最新可用版本
"""

import sys
import subprocess
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def main():
    print("=" * 60)
    print("Edge TTS 自动修复工具")
    print("=" * 60)
    print()
    
    try:
        from videotrans.tts.edge_tts_version_manager import (
            get_edge_tts_status,
            ensure_edge_tts_available,
            quick_fix_edge_tts
        )
        
        # 1. 获取当前状态
        print("[1/3] 检查当前 Edge TTS 状态...")
        status = get_edge_tts_status()
        print(f"  当前版本: {status['current_version']}")
        print(f"  推荐版本: {status['known_stable_versions'][0]}")
        print()
        
        # 2. 测试是否可用
        print("[2/3] 测试 Edge TTS 可用性...")
        success, message = ensure_edge_tts_available()
        
        if success:
            print(f"  ✅ Edge TTS 可用: {message}")
            print()
            print("=" * 60)
            print("Edge TTS 工作正常，无需修复")
            print("=" * 60)
            return 0
        else:
            print(f"  ❌ Edge TTS 不可用: {message}")
            print()
            
            # 3. 执行快速修复
            print("[3/3] 执行快速修复...")
            success, message = quick_fix_edge_tts()
            
            if success:
                print(f"  ✅ {message}")
                print()
                print("=" * 60)
                print("Edge TTS 修复成功！")
                print("=" * 60)
                return 0
            else:
                print(f"  ❌ {message}")
                print()
                print("=" * 60)
                print("自动修复失败，请尝试手动修复：")
                print("  1. 运行: 一键更新EdgeTTS到最新版本.bat")
                print("  2. 或手动运行: pip install edge-tts==7.2.7 --upgrade")
                print("=" * 60)
                return 1
    
    except Exception as e:
        print(f"❌ 修复过程出错: {e}")
        print()
        print("=" * 60)
        print("请尝试手动修复：")
        print("  运行: pip install edge-tts==7.2.7 --upgrade")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    exit_code = main()
    print()
    input("按任意键退出...")
    sys.exit(exit_code)
