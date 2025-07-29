#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全面诊断脚本 - 分析视频慢速和配音速度问题
"""

import sys
import os
import traceback
import subprocess
from pathlib import Path

def analyze_log_errors():
    """分析日志中的错误"""
    print("[SEARCH] 分析日志错误...")
    print("=" * 60)
    
    # 查找最新的日志文件
    log_dir = Path("logs")
    if not log_dir.exists():
        print("[ERROR] logs目录不存在")
        return
    
    log_files = list(log_dir.glob("*.log"))
    if not log_files:
        print("[ERROR] 未找到日志文件")
        return
    
    latest_log = max(log_files, key=lambda x: x.stat().st_mtime)
    print(f"📋 分析最新日志: {latest_log}")
    
    # 分析关键错误
    error_patterns = [
        "TTS完成但目标音频文件不存在",
        "解析视频时长失败",
        "原始视频文件不存在",
        "视频合并失败",
        "未找到对应的TTS音频",
        "获取视频时长失败",
        "调整音频时长失败"
    ]
    
    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            content = f.read()
            
        for pattern in error_patterns:
            count = content.count(pattern)
            if count > 0:
                print(f"[WARN] {pattern}: {count}次")
                
        # 检查智能调速相关日志
        smart_speed_patterns = [
            "智能精确调速处理",
            "PreciseSpeedRate",
            "视频片段.*速度比例",
            "调整视频速度",
            "精确调速处理成功"
        ]
        
        print("\n[AIM] 智能调速系统检查:")
        for pattern in smart_speed_patterns:
            count = content.count(pattern)
            if count > 0:
                print(f"[OK] {pattern}: {count}次")
            else:
                print(f"[ERROR] {pattern}: 未找到")
                
    except Exception as e:
        print(f"[ERROR] 日志分析失败: {e}")

def check_configuration():
    """检查配置设置"""
    print("\n[CONFIG] 检查配置设置...")
    print("=" * 60)
    
    try:
        from videotrans.configure import config
        from videotrans.task.trans_create import TransCreate
        
        # 检查默认配置
        print("📋 默认配置检查:")
        print(f"   - voice_autorate: {getattr(config, 'voice_autorate', 'Not Set')}")
        print(f"   - video_autorate: {getattr(config, 'video_autorate', 'Not Set')}")
        print(f"   - use_smart_speed_adjustment: {getattr(config, 'use_smart_speed_adjustment', 'Not Set')}")
        print(f"   - fill_empty_segments_with_background: {getattr(config, 'fill_empty_segments_with_background', 'Not Set')}")
        print(f"   - dynamic_video_segment_adjustment: {getattr(config, 'dynamic_video_segment_adjustment', 'Not Set')}")
        print(f"   - disable_voice_interval: {getattr(config, 'disable_voice_interval', 'Not Set')}")
        
    except Exception as e:
        print(f"[ERROR] 配置检查失败: {e}")

def test_precise_speed_rate():
    """测试PreciseSpeedRate功能"""
    print("\n[AIM] 测试PreciseSpeedRate功能...")
    print("=" * 60)
    
    try:
        from videotrans.task._rate import PreciseSpeedRate
        
        # 创建测试配置
        test_config = {
            'novoice_mp4': 'test_video.mp4',
            'source_sub': 'test_source.srt',
            'target_sub': 'test_target.srt',
            'cache_folder': 'test_cache'
        }
        
        # 创建测试TTS队列
        test_queue = [
            {
                'start_time': 0,
                'end_time': 5000,
                'text': '测试文本1',
                'start_time_source': 0,
                'end_time_source': 5000
            },
            {
                'start_time': 5000,
                'end_time': 10000,
                'text': '测试文本2',
                'start_time_source': 5000,
                'end_time_source': 10000
            }
        ]
        
        print("[OK] PreciseSpeedRate类导入成功")
        print(f"[STATS] 测试TTS队列长度: {len(test_queue)}")
        
        # 检查关键方法
        methods_to_check = [
            '_process_video_segment',
            '_process_audio_segment',
            '_adjust_video_speed',
            '_extract_video_segment',
            'run'
        ]
        
        print("\n[SEARCH] 检查关键方法:")
        for method in methods_to_check:
            if hasattr(PreciseSpeedRate, method):
                print(f"[OK] {method}: 存在")
            else:
                print(f"[ERROR] {method}: 缺失")
                
    except Exception as e:
        print(f"[ERROR] PreciseSpeedRate测试失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")

def check_ffmpeg_installation():
    """检查FFmpeg安装"""
    print("\n[CINEMA] 检查FFmpeg安装...")
    print("=" * 60)
    
    try:
        from videotrans.configure import config
        
        # 检查FFmpeg路径
        ffmpeg_path = getattr(config, 'FFMPEG_BIN', None)
        ffprobe_path = getattr(config, 'FFPROBE_BIN', None)
        
        print(f"📋 FFmpeg路径: {ffmpeg_path}")
        print(f"📋 FFprobe路径: {ffprobe_path}")
        
        # 测试FFmpeg命令
        if ffmpeg_path:
            try:
                result = subprocess.run([ffmpeg_path, '-version'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print("[OK] FFmpeg命令可用")
                else:
                    print("[ERROR] FFmpeg命令不可用")
            except Exception as e:
                print(f"[ERROR] FFmpeg测试失败: {e}")
        
        if ffprobe_path:
            try:
                result = subprocess.run([ffprobe_path, '-version'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print("[OK] FFprobe命令可用")
                else:
                    print("[ERROR] FFprobe命令不可用")
            except Exception as e:
                print(f"[ERROR] FFprobe测试失败: {e}")
                
    except Exception as e:
        print(f"[ERROR] FFmpeg检查失败: {e}")

def analyze_voice_rate_settings():
    """分析配音速度设置"""
    print("\n[MELODY] 分析配音速度设置...")
    print("=" * 60)
    
    try:
        # 检查sp.py中的配置
        with open('sp.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找配音速度相关配置
        voice_rate_patterns = [
            r"'voice_rate':\s*'([^']*)'",
            r"'voice_rate':\s*([^,]+)",
            r"voice_rate\s*=\s*([^,\n]+)"
        ]
        
        print("📋 配音速度配置:")
        for pattern in voice_rate_patterns:
            import re
            matches = re.findall(pattern, content)
            if matches:
                for match in matches:
                    print(f"   - {match}")
        
        # 检查默认1.2倍速设置
        if "'voice_rate': '+20%'" in content:
            print("[OK] 找到默认1.2倍速设置")
        else:
            print("[ERROR] 未找到默认1.2倍速设置")
            
        # 检查智能调速配置
        smart_configs = [
            "use_smart_speed_adjustment",
            "fill_empty_segments_with_background",
            "dynamic_video_segment_adjustment",
            "disable_voice_interval"
        ]
        
        print("\n[CONFIG] 智能调速配置:")
        for config_name in smart_configs:
            if config_name in content:
                print(f"[OK] {config_name}: 已配置")
            else:
                print(f"[ERROR] {config_name}: 未配置")
                
    except Exception as e:
        print(f"[ERROR] 配音速度分析失败: {e}")

def check_video_speed_logic():
    """检查视频速度调整逻辑"""
    print("\n[CINEMA] 检查视频速度调整逻辑...")
    print("=" * 60)
    
    try:
        with open('videotrans/task/_rate.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查关键逻辑
        key_logic_checks = [
            ("视频速度比例计算", "speed_ratio = original_video_duration / target_duration_ms"),
            ("短句子处理", "短句子不执行加速效果"),
            ("空片段处理", "空片段特殊处理"),
            ("FFmpeg速度调整", "setpts="),
            ("速度限制", "max(0.2, min(3.0, speed_ratio))")
        ]
        
        for check_name, pattern in key_logic_checks:
            if pattern in content:
                print(f"[OK] {check_name}: 存在")
            else:
                print(f"[ERROR] {check_name}: 缺失")
        
        # 检查具体的方法实现
        methods_to_check = [
            "_process_video_segment",
            "_adjust_video_speed",
            "_extract_video_segment"
        ]
        
        print("\n[SEARCH] 关键方法检查:")
        for method in methods_to_check:
            if f"def {method}" in content:
                print(f"[OK] {method}: 已实现")
            else:
                print(f"[ERROR] {method}: 未实现")
                
    except Exception as e:
        print(f"[ERROR] 视频速度逻辑检查失败: {e}")

def generate_recommendations():
    """生成修复建议"""
    print("\n[TIP] 修复建议...")
    print("=" * 60)
    
    print("[CONFIG] 主要问题分析:")
    print("1. TTS音频文件不存在 - 导致智能调速系统无法正常工作")
    print("2. 视频时长解析失败 - 影响速度比例计算")
    print("3. 原始视频文件不存在 - 无法提取背景音频")
    print("4. 智能调速系统可能未被正确调用")
    
    print("\n[AIM] 修复步骤:")
    print("1. 确保TTS音频文件正确生成")
    print("2. 修复视频时长解析问题")
    print("3. 确保原始视频文件路径正确")
    print("4. 验证智能调速系统调用流程")
    print("5. 检查FFmpeg命令执行")
    
    print("\n[START] 立即行动:")
    print("1. 检查TTS音频生成过程")
    print("2. 验证视频文件路径和格式")
    print("3. 测试智能调速系统独立运行")
    print("4. 检查配置文件传递")

def main():
    """主函数"""
    print("[START] 开始全面诊断...")
    print("=" * 80)
    
    # 执行各项检查
    analyze_log_errors()
    check_configuration()
    test_precise_speed_rate()
    check_ffmpeg_installation()
    analyze_voice_rate_settings()
    check_video_speed_logic()
    generate_recommendations()
    
    print("\n" + "=" * 80)
    print("[SUCCESS] 诊断完成！")
    print("[TIP] 请根据上述分析结果进行针对性修复")

if __name__ == "__main__":
    main() 