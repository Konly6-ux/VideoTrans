#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试自动重启功能
"""

import sys
import os
import time

def test_restart():
    """测试重启功能"""
    print("=" * 80)
    print("测试自动重启功能")
    print("=" * 80)
    print()
    
    # 检测环境
    is_frozen = getattr(sys, 'frozen', False)
    print(f"[ENV] 运行环境: {'打包环境（EXE）' if is_frozen else '开发环境（Python）'}")
    print(f"[ENV] 可执行文件: {sys.executable}")
    print(f"[ENV] 脚本路径: {sys.argv[0]}")
    print(f"[ENV] 命令行参数: {sys.argv[1:]}")
    print()
    
    # 检查是否是重启后的进程
    if '--restarted' in sys.argv:
        print("✅ 这是重启后的进程")
        print("✅ 自动重启功能测试成功！")
        print()
        print("=" * 80)
        return True
    
    # 第一次运行，准备重启
    print("[TEST] 这是第一次运行")
    print("[TEST] 3 秒后将自动重启...")
    print()
    
    for i in range(3, 0, -1):
        print(f"   {i}...")
        time.sleep(1)
    
    print()
    print("[RESTART] 正在重启...")
    
    # 执行重启
    try:
        import subprocess
        
        if is_frozen:
            # 打包环境
            executable = sys.executable
            args = sys.argv[1:] + ['--restarted']
            
            print(f"[RESTART] 打包环境重启")
            print(f"[RESTART] 命令: {executable} {' '.join(args)}")
            
            if sys.platform == 'win32':
                subprocess.Popen(
                    [executable] + args,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
                    close_fds=True
                )
            else:
                subprocess.Popen([executable] + args, close_fds=True)
        else:
            # 开发环境
            python = sys.executable
            script = sys.argv[0]
            args = sys.argv[1:] + ['--restarted']
            
            print(f"[RESTART] 开发环境重启")
            print(f"[RESTART] 命令: {python} {script} {' '.join(args)}")
            
            if sys.platform == 'win32':
                subprocess.Popen(
                    [python, script] + args,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
                    close_fds=True
                )
            else:
                subprocess.Popen([python, script] + args, close_fds=True)
        
        print("[RESTART] 新进程已启动")
        print("[EXIT] 当前进程即将退出...")
        print()
        
        # 等待一下确保新进程启动
        time.sleep(1)
        
        return True
    
    except Exception as e:
        print(f"[ERROR] 重启失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    success = test_restart()
    print()
    
    if '--restarted' not in sys.argv:
        print("按 Enter 键退出...")
        try:
            input()
        except:
            pass
    
    sys.exit(0 if success else 1)
