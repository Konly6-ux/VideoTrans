#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安装旧版本的 edge-tts 用于测试自动更新功能
"""

import sys
import io
import contextlib

def install_old_version():
    """安装旧版本 edge-tts"""
    print("=" * 80)
    print("安装旧版本 edge-tts (6.1.19) 用于测试")
    print("=" * 80)
    print()
    
    # 使用已知不可用的版本
    old_version = "6.1.19"
    
    print(f"[1/3] 准备安装 edge-tts=={old_version}...")
    print(f"      这个版本已知会返回 403 错误")
    print()
    
    try:
        from pip._internal.cli.main import main as pip_main
        
        pip_args = [
            "install", f"edge-tts=={old_version}",
            "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
            "--force-reinstall",  # 强制重新安装
            "--no-deps",  # 不安装依赖（加快速度）
            "--disable-pip-version-check"
        ]
        
        print(f"[2/3] 正在安装...")
        
        # 重定向输出
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()
        
        with contextlib.redirect_stdout(stdout_buffer), contextlib.redirect_stderr(stderr_buffer):
            exit_code = pip_main(pip_args)
        
        if exit_code == 0:
            print(f"✅ 安装成功")
            print()
            
            # 验证版本
            print(f"[3/3] 验证安装...")
            try:
                # 强制重新加载模块
                if 'edge_tts' in sys.modules:
                    del sys.modules['edge_tts']
                
                import edge_tts
                print(f"✅ 当前版本: {edge_tts.__version__}")
                
                if edge_tts.__version__ == old_version:
                    print(f"✅ 版本确认正确")
                else:
                    print(f"⚠️ 版本不匹配: 期望 {old_version}, 实际 {edge_tts.__version__}")
                
                print()
                print("=" * 80)
                print("准备完成！现在可以测试自动更新功能了")
                print("=" * 80)
                print()
                print("下一步:")
                print("  1. 运行: python test_auto_update_full.py")
                print("  2. 或者启动主程序，点击'开始处理'")
                print()
                
                return True
            
            except ImportError as e:
                print(f"❌ 导入失败: {e}")
                return False
        else:
            stdout_text = stdout_buffer.getvalue()
            stderr_text = stderr_buffer.getvalue()
            print(f"❌ 安装失败")
            if stdout_text:
                print(f"STDOUT: {stdout_text[:200]}")
            if stderr_text:
                print(f"STDERR: {stderr_text[:200]}")
            return False
    
    except ImportError:
        print(f"❌ pip._internal 不可用")
        print(f"   尝试使用 subprocess 方式...")
        
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", f"edge-tts=={old_version}",
             "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
             "--force-reinstall", "--no-deps", "--disable-pip-version-check"],
            capture_output=True, text=True
        )
        
        if result.returncode == 0:
            print(f"✅ 安装成功")
            return True
        else:
            print(f"❌ 安装失败: {result.stderr[:200]}")
            return False
    
    except Exception as e:
        print(f"❌ 安装异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    success = install_old_version()
    print()
    
    sys.exit(0 if success else 1)
