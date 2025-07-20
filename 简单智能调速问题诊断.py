#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单智能调速问题诊断
快速诊断智能调速功能的问题所在
"""

import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def diagnose_smart_speed_issue():
    """诊断智能调速问题"""
    print("🔍 智能调速问题诊断")
    print("=" * 60)
    
    try:
        # 1. 检查模块导入
        print("1️⃣ 检查模块导入...")
        try:
            from videotrans.task._rate import SmartSpeedRate
            print("  ✅ SmartSpeedRate模块导入成功")
        except Exception as e:
            print(f"  ❌ SmartSpeedRate模块导入失败: {e}")
            return False
        
        try:
            from videotrans.configure import config
            print("  ✅ config模块导入成功")
        except Exception as e:
            print(f"  ❌ config模块导入失败: {e}")
            return False
        
        # 2. 检查FFmpeg路径
        print("\n2️⃣ 检查FFmpeg路径...")
        try:
            ffmpeg_path = config.FFMPEG_BIN
            ffprobe_path = config.FFPROBE_BIN
            print(f"  📁 FFmpeg路径: {ffmpeg_path}")
            print(f"  📁 FFprobe路径: {ffprobe_path}")
            
            if Path(ffmpeg_path).exists():
                print("  ✅ FFmpeg文件存在")
            else:
                print("  ❌ FFmpeg文件不存在")
            
            if Path(ffprobe_path).exists():
                print("  ✅ FFprobe文件存在")
            else:
                print("  ❌ FFprobe文件不存在")
        except Exception as e:
            print(f"  ❌ 检查FFmpeg路径失败: {e}")
        
        # 3. 检查桌面文件
        print("\n3️⃣ 检查桌面文件...")
        desktop_path = Path.home() / "Desktop"
        video_files = list(desktop_path.glob("*.mp4"))
        srt_files = list(desktop_path.glob("*.srt"))
        
        print(f"  📁 桌面视频文件: {len(video_files)} 个")
        print(f"  📁 桌面字幕文件: {len(srt_files)} 个")
        
        if video_files:
            print(f"  ✅ 找到视频文件: {video_files[0].name}")
        else:
            print("  ❌ 没有找到视频文件")
        
        if srt_files:
            print(f"  ✅ 找到字幕文件: {srt_files[0].name}")
        else:
            print("  ❌ 没有找到字幕文件")
        
        # 4. 检查智能调速条件
        print("\n4️⃣ 检查智能调速条件...")
        
        # 模拟不同的配置条件
        test_conditions = [
            {'video_autorate': True, 'video_rate': '1.5', 'expected': True},
            {'video_autorate': True, 'video_rate': '1.0', 'expected': False},
            {'video_autorate': False, 'video_rate': '2.0', 'expected': False},
            {'video_autorate': True, 'video_rate': '2.0', 'expected': True}
        ]
        
        for i, condition in enumerate(test_conditions, 1):
            shoud_video_rate = condition['video_autorate'] and int(float(condition['video_rate'])) > 1
            print(f"  条件{i}: video_autorate={condition['video_autorate']}, video_rate={condition['video_rate']}")
            print(f"    计算结果: {shoud_video_rate}, 期望: {condition['expected']}")
            if shoud_video_rate == condition['expected']:
                print("    ✅ 条件检查正确")
            else:
                print("    ❌ 条件检查错误")
        
        # 5. 检查配置文件
        print("\n5️⃣ 检查配置文件...")
        try:
            video_autorate = config.settings.get('video_autorate', False)
            video_rate = config.settings.get('video_rate', '1.0')
            print(f"  📋 当前video_autorate: {video_autorate}")
            print(f"  📋 当前video_rate: {video_rate}")
            
            current_condition = video_autorate and int(float(video_rate)) > 1
            print(f"  🎯 当前是否满足智能调速条件: {current_condition}")
            
            if current_condition:
                print("  ✅ 当前配置满足智能调速条件")
            else:
                print("  ❌ 当前配置不满足智能调速条件")
                print("  💡 要启用智能调速，需要设置:")
                print("     - video_autorate = True")
                print("     - video_rate > 1.0")
        except Exception as e:
            print(f"  ❌ 检查配置文件失败: {e}")
        
        # 6. 检查日志配置
        print("\n6️⃣ 检查日志配置...")
        try:
            log_level = config.settings.get('log_level', 'INFO')
            print(f"  📋 日志级别: {log_level}")
            print("  ✅ 日志配置正常")
        except Exception as e:
            print(f"  ❌ 检查日志配置失败: {e}")
        
        print("\n" + "=" * 60)
        print("🔍 诊断完成")
        
        # 总结问题
        print("\n📋 问题总结:")
        if not video_files:
            print("  ❌ 缺少测试视频文件")
        if not srt_files:
            print("  ❌ 缺少测试字幕文件")
        
        current_condition = config.settings.get('video_autorate', False) and int(float(config.settings.get('video_rate', '1.0'))) > 1
        if not current_condition:
            print("  ❌ 当前配置不满足智能调速条件")
            print("  💡 解决方案:")
            print("     1. 在配置中设置 video_autorate = True")
            print("     2. 在配置中设置 video_rate > 1.0 (例如: 1.5)")
            print("     3. 或者在代码中直接调用智能调速功能")
        
        return True
        
    except Exception as e:
        print(f"❌ 诊断过程出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    diagnose_smart_speed_issue() 