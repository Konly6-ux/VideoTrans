#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg命令增强器 - 自动添加静默参数
参考：https://www.codeleading.com/article/84265634706/
"""

import re
import shlex

def enhance_ffmpeg_command(command):
    """
    增强FFmpeg命令，自动添加静默参数
    
    Args:
        command: 原始FFmpeg命令（字符串或列表）
    
    Returns:
        增强后的FFmpeg命令
    """
    if isinstance(command, list):
        # 如果是列表，转换为字符串处理
        cmd_str = ' '.join(command)
        enhanced_str = enhance_ffmpeg_command_string(cmd_str)
        return shlex.split(enhanced_str)
    elif isinstance(command, str):
        return enhance_ffmpeg_command_string(command)
    else:
        return command

def enhance_ffmpeg_command_string(cmd_str):
    """
    增强FFmpeg命令字符串
    
    Args:
        cmd_str: 原始FFmpeg命令字符串
    
    Returns:
        增强后的FFmpeg命令字符串
    """
    if not cmd_str or 'ffmpeg' not in cmd_str.lower():
        return cmd_str
    
    # 检查是否已经包含静默参数
    if '-v' in cmd_str and ('-8' in cmd_str or 'quiet' in cmd_str):
        return cmd_str
    
    # 分析命令结构
    parts = shlex.split(cmd_str)
    enhanced_parts = []
    
    # 查找输出部分（通常在最后一个参数之前）
    output_index = -1
    for i, part in enumerate(parts):
        if part.startswith('-') and not part.startswith('-i'):
            # 这可能是输出选项
            output_index = i
            break
    
    # 在输出选项前插入静默参数
    if output_index >= 0:
        enhanced_parts = parts[:output_index] + ['-v', '-8'] + parts[output_index:]
    else:
        # 如果没有找到明确的输出选项，在ffmpeg后添加
        enhanced_parts = parts[:1] + ['-v', '-8'] + parts[1:]
    
    return ' '.join(enhanced_parts)

def enhance_ffmpeg_arguments(args):
    """
    增强FFmpeg参数列表
    
    Args:
        args: 原始FFmpeg参数列表
    
    Returns:
        增强后的FFmpeg参数列表
    """
    if not args or not isinstance(args, list):
        return args
    
    # 检查是否包含ffmpeg
    if not any('ffmpeg' in str(arg).lower() for arg in args):
        return args
    
    # 检查是否已经包含静默参数
    if '-v' in args and ('-8' in args or 'quiet' in args):
        return args
    
    enhanced_args = []
    output_found = False
    
    for i, arg in enumerate(args):
        enhanced_args.append(arg)
        
        # 在第一个输出选项前插入静默参数
        if not output_found and arg.startswith('-') and not arg.startswith('-i'):
            if arg not in ['-v', '-8', '-y', '-f']:  # 不是静默相关参数
                enhanced_args.insert(i, '-8')
                enhanced_args.insert(i, '-v')
                output_found = True
    
    # 如果没有找到输出选项，在ffmpeg后添加
    if not output_found:
        for i, arg in enumerate(args):
            if 'ffmpeg' in str(arg).lower():
                enhanced_args.insert(i + 1, '-v')
                enhanced_args.insert(i + 2, '-8')
                break
    
    return enhanced_args

# 全局补丁函数
def patch_ffmpeg_commands():
    """全局补丁FFmpeg命令"""
    import subprocess
    
    # 补丁subprocess.run
    original_run = subprocess.run
    
    def patched_run(*args, **kwargs):
        cmd = args[0] if args else kwargs.get('cmd', [])
        if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
            enhanced_cmd = enhance_ffmpeg_arguments(cmd)
            print(f"[ENHANCER] 增强FFmpeg命令: {' '.join(cmd)} -> {' '.join(enhanced_cmd)}")
            return original_run(enhanced_cmd, *args[1:], **kwargs)
        return original_run(*args, **kwargs)
    
    # 补丁subprocess.Popen
    original_popen = subprocess.Popen
    
    def patched_popen(*args, **kwargs):
        cmd = args[0] if args else kwargs.get('cmd', [])
        if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
            enhanced_cmd = enhance_ffmpeg_arguments(cmd)
            print(f"[ENHANCER] 增强FFmpeg命令: {' '.join(cmd)} -> {' '.join(enhanced_cmd)}")
            return original_popen(enhanced_cmd, *args[1:], **kwargs)
        return original_popen(*args, **kwargs)
    
    # 应用补丁
    subprocess.run = patched_run
    subprocess.Popen = patched_popen
    
    print("[ENHANCER] FFmpeg命令增强器已应用")

# 在模块导入时自动应用补丁
patch_ffmpeg_commands() 