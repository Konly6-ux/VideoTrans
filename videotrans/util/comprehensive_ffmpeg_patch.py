#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
综合FFmpeg弹窗禁用补丁 - 结合多种方法彻底解决弹窗问题
参考：
1. https://cloud.tencent.com/developer/ask/sof/1196758 - CREATE_NO_WINDOW方案
2. https://www.cnblogs.com/hard-snail/p/12154532.html - shell=True方案
"""

import os
import sys
import subprocess
import importlib

def apply_comprehensive_ffmpeg_patch():
    """应用综合FFmpeg弹窗禁用补丁"""
    try:
        print("[COMPREHENSIVE] 开始应用综合FFmpeg弹窗禁用补丁...")
        
        # 方法1: 设置环境变量
        os.environ['FFMPEG_NO_WINDOW'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        
        # 方法2: 补丁subprocess.run
        original_run = subprocess.run
        
        def patched_run(*args, **kwargs):
            """补丁的subprocess.run函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 强制添加无窗口标志
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
                
                # 添加输出捕获
                if 'capture_output' not in kwargs and 'stdout' not in kwargs:
                    kwargs['capture_output'] = True
                if 'text' not in kwargs:
                    kwargs['text'] = True
                
                print(f"[COMPREHENSIVE] 拦截subprocess.run FFmpeg调用: {' '.join(cmd)}")
            
            return original_run(*args, **kwargs)
        
        # 方法3: 补丁subprocess.Popen
        original_popen = subprocess.Popen
        
        def patched_popen(*args, **kwargs):
            """补丁的subprocess.Popen函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 强制添加无窗口标志
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
                
                # 确保输出被捕获（不强制使用shell=True，避免命令执行问题）
                if 'stdout' not in kwargs:
                    kwargs['stdout'] = subprocess.PIPE
                if 'stderr' not in kwargs:
                    kwargs['stderr'] = subprocess.PIPE
                
                print(f"[COMPREHENSIVE] 拦截subprocess.Popen FFmpeg调用: {' '.join(cmd)}")
            
            return original_popen(*args, **kwargs)
        
        # 应用补丁
        subprocess.run = patched_run
        subprocess.Popen = patched_popen
        
        # 方法4: 尝试补丁ffmpeg库（如果存在）
        try:
            patch_ffmpeg_library()
        except Exception as e:
            print(f"[COMPREHENSIVE] ffmpeg库补丁失败: {e}")
        
        print("[COMPREHENSIVE] 综合FFmpeg弹窗禁用补丁已应用")
        return True
        
    except Exception as e:
        print(f"[COMPREHENSIVE] 综合FFmpeg补丁应用失败: {e}")
        return False

def patch_ffmpeg_library():
    """补丁ffmpeg库的_probe.py和_run.py文件"""
    try:
        # 尝试导入ffmpeg库
        import ffmpeg
        
        # 获取ffmpeg库路径
        ffmpeg_path = os.path.dirname(ffmpeg.__file__)
        if ffmpeg_path is None:
            print("[COMPREHENSIVE] 无法获取ffmpeg库路径，跳过库补丁")
            return
            
        probe_file = os.path.join(ffmpeg_path, '_probe.py')
        run_file = os.path.join(ffmpeg_path, '_run.py')
        
        print(f"[COMPREHENSIVE] 找到ffmpeg库路径: {ffmpeg_path}")
        
        # 补丁_probe.py
        if os.path.exists(probe_file):
            patch_probe_file(probe_file)
        
        # 补丁_run.py
        if os.path.exists(run_file):
            patch_run_file(run_file)
            
    except ImportError:
        print("[COMPREHENSIVE] ffmpeg库未安装，跳过库补丁")
    except Exception as e:
        print(f"[COMPREHENSIVE] ffmpeg库补丁过程中出错: {e}")

def patch_probe_file(probe_file):
    """补丁_probe.py文件"""
    try:
        with open(probe_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经补丁过
        if 'shell=True' in content and 'stdin=subprocess.PIPE' in content:
            print("[COMPREHENSIVE] _probe.py已经补丁过")
            return
        
        # 备份原文件
        backup_file = probe_file + '.backup'
        if not os.path.exists(backup_file):
            with open(backup_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[COMPREHENSIVE] 已备份_probe.py到: {backup_file}")
        
        # 应用补丁
        # 查找并替换subprocess.Popen调用
        old_pattern = "p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)"
        new_pattern = """p = subprocess.Popen(args, shell=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)"""
        
        if old_pattern in content:
            content = content.replace(old_pattern, new_pattern)
            
            # 添加sys导入
            if 'import sys' not in content:
                content = content.replace('import subprocess', 'import subprocess\nimport sys')
            
            # 写回文件
            with open(probe_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("[COMPREHENSIVE] _probe.py补丁成功")
        else:
            print("[COMPREHENSIVE] _probe.py中未找到目标模式")
            
    except Exception as e:
        print(f"[COMPREHENSIVE] _probe.py补丁失败: {e}")

def patch_run_file(run_file):
    """补丁_run.py文件"""
    try:
        with open(run_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经补丁过
        if 'shell=True' in content and 'stdin=subprocess.PIPE' in content:
            print("[COMPREHENSIVE] _run.py已经补丁过")
            return
        
        # 备份原文件
        backup_file = run_file + '.backup'
        if not os.path.exists(backup_file):
            with open(backup_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[COMPREHENSIVE] 已备份_run.py到: {backup_file}")
        
        # 应用补丁
        # 查找并替换subprocess.Popen调用
        old_pattern = "return subprocess.Popen(args, stdin=pipe_stdin, stdout=stdout_stream, stderr=stderr_stream)"
        new_pattern = """return subprocess.Popen(args, shell=True, stdin=subprocess.PIPE, stdout=stdout_stream, stderr=stderr_stream, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)"""
        
        if old_pattern in content:
            content = content.replace(old_pattern, new_pattern)
            
            # 添加sys导入
            if 'import sys' not in content:
                content = content.replace('import subprocess', 'import subprocess\nimport sys')
            
            # 写回文件
            with open(run_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("[COMPREHENSIVE] _run.py补丁成功")
        else:
            print("[COMPREHENSIVE] _run.py中未找到目标模式")
            
    except Exception as e:
        print(f"[COMPREHENSIVE] _run.py补丁失败: {e}")

# 在模块导入时自动应用补丁
apply_comprehensive_ffmpeg_patch() 