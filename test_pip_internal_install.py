#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试使用 pip._internal API 安装包（绕过 subprocess 拦截器）
"""

import sys
import io
import contextlib

def test_pip_internal_install():
    """测试 pip._internal API 安装"""
    print("=" * 60)
    print("测试 pip._internal API 安装")
    print("=" * 60)
    print()
    
    try:
        from pip._internal.cli.main import main as pip_main
        
        # 测试安装一个小包
        package_spec = "edge-tts==7.2.7"
        
        pip_args = [
            "install", package_spec,
            "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
            "--upgrade", "--quiet", "--disable-pip-version-check"
        ]
        
        print(f"[TEST] 使用 pip._internal API 安装 {package_spec}...")
        print(f"[ARGS] {pip_args}")
        print()
        
        # 重定向输出
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()
        
        with contextlib.redirect_stdout(stdout_buffer), contextlib.redirect_stderr(stderr_buffer):
            exit_code = pip_main(pip_args)
        
        stdout_text = stdout_buffer.getvalue()
        stderr_text = stderr_buffer.getvalue()
        
        print(f"[EXIT_CODE] {exit_code}")
        print()
        
        if stdout_text:
            print("[STDOUT]")
            print(stdout_text)
            print()
        
        if stderr_text:
            print("[STDERR]")
            print(stderr_text)
            print()
        
        if exit_code == 0:
            print("✅ 安装成功！")
            
            # 验证安装
            try:
                import edge_tts
                print(f"✅ 验证成功：edge_tts 版本 {edge_tts.__version__}")
            except ImportError as e:
                print(f"⚠️ 导入失败：{e}")
        else:
            print("❌ 安装失败")
        
        return exit_code == 0
    
    except ImportError as e:
        print(f"❌ pip._internal 不可用: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_pip_internal_install()
    sys.exit(0 if success else 1)
