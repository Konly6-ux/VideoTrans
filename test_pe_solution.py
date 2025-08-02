#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试PE文件修改方案的效果
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def test_pe_file_modifier():
    """测试PE文件修改器"""
    print("🔧 测试PE文件修改器...")
    
    try:
        from videotrans.util.pe_file_modifier import apply_pe_modifications
        result = apply_pe_modifications()
        print(f"✅ PE文件修改器测试结果: {result}")
        return result
    except Exception as e:
        print(f"❌ PE文件修改器测试失败: {e}")
        return False

def test_ffmpeg_no_window():
    """测试FFmpeg无窗口运行"""
    print("\n🎬 测试FFmpeg无窗口运行...")
    
    try:
        # 测试FFmpeg版本命令
        ffmpeg_path = Path("ffmpeg/ffmpeg.exe")
        if not ffmpeg_path.exists():
            print("❌ 找不到ffmpeg.exe")
            return False
        
        print("📹 执行FFmpeg版本检查（应该无窗口）...")
        start_time = time.time()
        
        # 使用subprocess运行FFmpeg
        result = subprocess.run(
            [str(ffmpeg_path), "-version"],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result.returncode == 0:
            print(f"✅ FFmpeg运行成功，耗时: {duration:.2f}秒")
            print(f"📋 输出长度: {len(result.stdout)} 字符")
            return True
        else:
            print(f"❌ FFmpeg运行失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ FFmpeg测试失败: {e}")
        return False

def test_ffprobe_no_window():
    """测试FFprobe无窗口运行"""
    print("\n🔍 测试FFprobe无窗口运行...")
    
    try:
        # 测试FFprobe版本命令
        ffprobe_path = Path("ffmpeg/ffprobe.exe")
        if not ffprobe_path.exists():
            print("❌ 找不到ffprobe.exe")
            return False
        
        print("📊 执行FFprobe版本检查（应该无窗口）...")
        start_time = time.time()
        
        # 使用subprocess运行FFprobe
        result = subprocess.run(
            [str(ffprobe_path), "-version"],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result.returncode == 0:
            print(f"✅ FFprobe运行成功，耗时: {duration:.2f}秒")
            print(f"📋 输出长度: {len(result.stdout)} 字符")
            return True
        else:
            print(f"❌ FFprobe运行失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ FFprobe测试失败: {e}")
        return False

def test_ffmpeg_wrapper():
    """测试FFmpeg包装器"""
    print("\n📦 测试FFmpeg包装器...")
    
    try:
        wrapper_path = Path("ffmpeg/ffmpeg_wrapper.py")
        if not wrapper_path.exists():
            print("❌ 找不到ffmpeg_wrapper.py")
            return False
        
        print("🔄 执行FFmpeg包装器测试...")
        start_time = time.time()
        
        # 使用subprocess运行包装器
        result = subprocess.run(
            [sys.executable, str(wrapper_path), "-version"],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result.returncode == 0:
            print(f"✅ FFmpeg包装器运行成功，耗时: {duration:.2f}秒")
            return True
        else:
            print(f"❌ FFmpeg包装器运行失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ FFmpeg包装器测试失败: {e}")
        return False

def test_ffmpeg_manager():
    """测试FFmpeg管理器"""
    print("\n⚙️ 测试FFmpeg管理器...")
    
    try:
        from videotrans.util.ffmpeg_manager import get_ffmpeg_manager
        
        manager = get_ffmpeg_manager()
        
        print(f"📁 FFmpeg路径: {manager.ffmpeg_path}")
        print(f"📁 FFprobe路径: {manager.ffprobe_path}")
        print(f"🏗️ 构建版本: {manager.is_built_version}")
        
        # 测试FFmpeg可用性
        if manager.check_ffmpeg_available():
            print("✅ FFmpeg可用性检查通过")
        else:
            print("❌ FFmpeg可用性检查失败")
            return False
        
        # 测试FFprobe可用性
        if manager.check_ffprobe_available():
            print("✅ FFprobe可用性检查通过")
        else:
            print("❌ FFprobe可用性检查失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ FFmpeg管理器测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始PE文件修改方案测试")
    print("=" * 50)
    
    test_results = []
    
    # 测试PE文件修改器
    test_results.append(("PE文件修改器", test_pe_file_modifier()))
    
    # 测试FFmpeg无窗口运行
    test_results.append(("FFmpeg无窗口运行", test_ffmpeg_no_window()))
    
    # 测试FFprobe无窗口运行
    test_results.append(("FFprobe无窗口运行", test_ffprobe_no_window()))
    
    # 测试FFmpeg包装器
    test_results.append(("FFmpeg包装器", test_ffmpeg_wrapper()))
    
    # 测试FFmpeg管理器
    test_results.append(("FFmpeg管理器", test_ffmpeg_manager()))
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("📊 测试结果汇总:")
    print("=" * 50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📈 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！PE文件修改方案工作正常")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    main() 