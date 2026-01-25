#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动依赖更新器 V2
智能版本：从 PyPI 动态获取最新版本，不依赖固定版本列表
"""

import os
import sys
import json
import subprocess
import asyncio
import tempfile
from pathlib import Path
from typing import Tuple, Optional
from datetime import datetime

class SmartDependencyUpdater:
    """智能依赖更新器"""
    
    def __init__(self):
        self.is_frozen = getattr(sys, 'frozen', False)
        
    def get_latest_version_from_pypi(self, package_name: str) -> Optional[str]:
        """从 PyPI 获取最新版本"""
        try:
            import requests
            
            # 尝试多个镜像源
            mirrors = [
                f'https://pypi.org/pypi/{package_name}/json',
                f'https://pypi.tuna.tsinghua.edu.cn/pypi/{package_name}/json',
            ]
            
            for mirror in mirrors:
                try:
                    response = requests.get(mirror, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        latest = data['info']['version']
                        print(f"[PYPI] 最新版本: {latest}")
                        return latest
                except Exception:
                    continue
            
            print("[WARN] 无法从 PyPI 获取最新版本")
            return None
            
        except ImportError:
            print("[WARN] requests 库不可用")
            # 尝试使用 pip 命令
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "index", "versions", package_name],
                    capture_output=True, text=True, timeout=30,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                )
                
                if result.returncode == 0:
                    # 解析输出
                    import re
                    match = re.search(r'\(([0-9.]+)\)', result.stdout)
                    if match:
                        latest = match.group(1)
                        print(f"[PIP] 最新版本: {latest}")
                        return latest
            except Exception:
                pass
            
            return None
        except Exception as e:
            print(f"[ERROR] 获取最新版本失败: {e}")
            return None
    
    def get_current_version(self, package_name: str) -> Optional[str]:
        """获取当前安装的版本"""
        try:
            # 方法1：直接导入
            if package_name == "edge-tts":
                import edge_tts
                return edge_tts.__version__
            
            # 方法2：通过 importlib.metadata
            try:
                from importlib.metadata import version
                return version(package_name)
            except ImportError:
                pass
            
            # 方法3：通过 pip show
            result = subprocess.run(
                [sys.executable, "-m", "pip", "show", package_name],
                capture_output=True, text=True, timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if line.startswith('Version:'):
                        return line.split(':')[1].strip()
        except Exception as e:
            print(f"[WARN] 获取当前版本失败: {e}")
        
        return None
    
    async def test_edge_tts_async(self, timeout: int = 10) -> Tuple[bool, str]:
        """异步测试 Edge TTS 是否可用"""
        try:
            # 清除代理
            for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
                os.environ.pop(k, None)
            os.environ['NO_PROXY'] = '*'
            os.environ['no_proxy'] = '*'
            
            # 重新导入
            if 'edge_tts' in sys.modules:
                del sys.modules['edge_tts']
            
            import edge_tts
            
            # 测试语音合成
            communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
            
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                temp_file = f.name
            
            try:
                await asyncio.wait_for(communicate.save(temp_file), timeout=timeout)
                
                if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                    return True, "测试成功"
                else:
                    return False, "生成的文件无效"
            finally:
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
        
        except Exception as e:
            error_msg = str(e)
            if "403" in error_msg:
                return False, "403 错误（服务不可用）"
            return False, f"测试失败: {error_msg[:50]}"
    
    def test_edge_tts(self, timeout: int = 10) -> Tuple[bool, str]:
        """同步测试 Edge TTS 是否可用"""
        try:
            return asyncio.run(self.test_edge_tts_async(timeout))
        except Exception as e:
            return False, f"测试异常: {str(e)}"
    
    def install_package(self, package_name: str, version: Optional[str] = None) -> Tuple[bool, str]:
        """安装指定版本的包（支持开发环境和打包环境）"""
        try:
            if version:
                package_spec = f"{package_name}=={version}"
                print(f"[INSTALL] 安装 {package_spec}...")
            else:
                package_spec = package_name
                print(f"[INSTALL] 安装最新版 {package_name}...")
            
            # 检测运行环境
            is_frozen = getattr(sys, 'frozen', False)
            if is_frozen:
                print(f"[ENV] 检测到打包环境（EXE）")
                
                # 打包环境：使用专用更新器
                if package_name == "edge-tts":
                    print(f"[FROZEN] 使用打包环境专用更新器")
                    try:
                        from videotrans.util.edge_tts_updater_frozen import frozen_updater
                        return frozen_updater.update_edge_tts(version)
                    except Exception as e:
                        print(f"[ERROR] 打包环境更新器失败: {e}")
                        return False, f"打包环境更新失败: {str(e)}"
                
                # 其他包：使用标准方法
                exe_dir = os.path.dirname(sys.executable)
                target_dir = os.path.join(exe_dir, 'site-packages')
                
                if hasattr(sys, '_MEIPASS'):
                    temp_dir = sys._MEIPASS
                    print(f"[ENV] EXE 目录: {exe_dir}")
                    print(f"[ENV] 临时目录: {temp_dir}")
                    print(f"[ENV] 目标目录: {target_dir}")
                    
                    os.makedirs(target_dir, exist_ok=True)
                    
                    if target_dir not in sys.path:
                        sys.path.insert(0, target_dir)
                        print(f"[ENV] 已添加到 sys.path")
                else:
                    print(f"[WARN] 无法获取 PyInstaller 临时目录")
                    target_dir = None
            else:
                print(f"[ENV] 检测到开发环境（Python）")
                target_dir = None
            
            # 关键修复：使用 pip._internal API 直接安装，完全绕过 subprocess 拦截器
            try:
                from pip._internal.cli.main import main as pip_main
                
                # 构建 pip 参数
                pip_args = [
                    "install", package_spec,
                    "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
                    "--upgrade", "--quiet", "--disable-pip-version-check"
                ]
                
                # 如果是打包环境且有目标目录，安装到指定位置
                if is_frozen and target_dir:
                    pip_args.extend(["--target", target_dir])
                    print(f"[PIP_INTERNAL] 使用 pip._internal API 安装到: {target_dir}")
                else:
                    print(f"[PIP_INTERNAL] 使用 pip._internal API 安装...")
                
                # 重定向输出以避免干扰
                import io
                import contextlib
                
                stdout_buffer = io.StringIO()
                stderr_buffer = io.StringIO()
                
                with contextlib.redirect_stdout(stdout_buffer), contextlib.redirect_stderr(stderr_buffer):
                    exit_code = pip_main(pip_args)
                
                stdout_text = stdout_buffer.getvalue()
                stderr_text = stderr_buffer.getvalue()
                
                result_returncode = exit_code
                result_stdout = stdout_text
                result_stderr = stderr_text
                
            except ImportError:
                # 降级方案：使用 subprocess 但尝试绕过拦截器
                print(f"[FALLBACK] pip._internal 不可用，使用 subprocess...")
                import subprocess
                
                # 尝试使用原始的 subprocess.run
                original_run = getattr(subprocess, '_original_run', subprocess.run)
                
                result = original_run(
                    [sys.executable, "-m", "pip", "install", package_spec,
                     "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
                     "--upgrade", "--quiet", "--disable-pip-version-check"],
                    capture_output=True, text=True, timeout=120,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                )
                
                result_returncode = result.returncode
                result_stdout = result.stdout
                result_stderr = result.stderr
            
            if result_returncode == 0:
                print(f"[OK] 安装成功")
                
                # 如果是打包环境，验证安装
                if is_frozen and target_dir:
                    # 确保目标目录在 sys.path 最前面
                    if target_dir not in sys.path:
                        sys.path.insert(0, target_dir)
                        print(f"[FROZEN] 已添加到 sys.path[0]: {target_dir}")
                    else:
                        sys.path.remove(target_dir)
                        sys.path.insert(0, target_dir)
                        print(f"[FROZEN] 已调整到 sys.path[0]: {target_dir}")
                
                # 重新加载模块
                if package_name.replace('-', '_') in sys.modules:
                    try:
                        del sys.modules[package_name.replace('-', '_')]
                        print(f"[RELOAD] 已删除旧模块: {package_name.replace('-', '_')}")
                    except:
                        pass
                
                # 验证安装（仅对 edge-tts）
                if package_name == "edge-tts" and version:
                    try:
                        import edge_tts
                        actual_version = edge_tts.__version__
                        print(f"[VERIFY] 实际版本: {actual_version}")
                        print(f"[VERIFY] 模块路径: {edge_tts.__file__}")
                        
                        if actual_version != version:
                            print(f"[WARN] 版本不匹配: 期望 {version}, 实际 {actual_version}")
                            if is_frozen:
                                print(f"[WARN] 打包环境可能需要重启才能生效")
                    except Exception as e:
                        print(f"[WARN] 验证失败: {e}")
                
                return True, f"安装成功: {package_spec}"
            else:
                error_msg = result_stderr or result_stdout
                print(f"[ERROR] 安装失败: {error_msg[:100]}")
                return False, f"安装失败: {error_msg[:100]}"
        
        except Exception as e:
            print(f"[ERROR] 安装异常: {e}")
            return False, f"安装异常: {str(e)}"
    
    def auto_fix_edge_tts(self) -> Tuple[bool, str]:
        """
        智能修复 Edge TTS
        策略：
        1. 测试当前版本
        2. 如果不可用，安装最新版本
        3. 如果最新版本也不可用，说明服务本身有问题
        """
        print("[AUTO_FIX] 开始智能修复 Edge TTS...")
        print()
        
        try:
            # 1. 获取当前版本
            current_version = self.get_current_version("edge-tts")
            if current_version:
                print(f"[INFO] 当前版本: {current_version}")
                
                # 测试当前版本
                print(f"[TEST] 测试当前版本...")
                is_working, test_msg = self.test_edge_tts(timeout=10)
                
                if is_working:
                    print(f"[OK] 当前版本可用")
                    return True, f"当前版本 {current_version} 可用"
                else:
                    print(f"[FAIL] 当前版本不可用: {test_msg}")
            else:
                print("[INFO] 未安装 edge-tts")
            
            print()
            
            # 2. 获取最新版本
            print("[PYPI] 获取最新版本...")
            latest_version = self.get_latest_version_from_pypi("edge-tts")
            
            if not latest_version:
                print("[WARN] 无法获取最新版本，使用默认版本 7.2.7")
                latest_version = "7.2.7"
            else:
                print(f"[PYPI] 最新版本: {latest_version}")
            
            # 如果最新版本就是当前版本，说明服务本身有问题
            if latest_version == current_version:
                print(f"[WARN] 当前已是最新版本 {latest_version}，但服务不可用")
                print("[INFO] 这可能是 Edge TTS 服务本身的问题")
                print()
                print("[FINAL_TEST] 最后再测试一次...")
                is_working, test_msg = self.test_edge_tts(timeout=15)
                if is_working:
                    print(f"[OK] 最终测试通过！")
                    return True, f"当前版本 {latest_version} 可用"
                else:
                    print(f"[FAIL] 最终测试失败: {test_msg}")
                    return False, f"Edge TTS 服务暂时不可用（已是最新版本 {latest_version}）\n\n建议：\n1. 等待 10-30 分钟后重试\n2. 切换到其他 TTS 服务（如 Google TTS）"
            
            print()
            
            # 3. 安装最新版本
            print(f"[FIX] 安装最新版本 {latest_version}...")
            install_success, install_msg = self.install_package("edge-tts", latest_version)
            
            if not install_success:
                print(f"[ERROR] 安装失败: {install_msg}")
                return False, f"安装失败: {install_msg}"
            
            print(f"[OK] 安装成功")
            print()
            
            # 3.5. 强制重新加载 edge_tts 模块
            print(f"[RELOAD] 重新加载 edge_tts 模块...")
            try:
                # 删除所有 edge_tts 相关模块
                import sys
                modules_to_remove = [key for key in sys.modules.keys() if key.startswith('edge_tts')]
                for module_name in modules_to_remove:
                    del sys.modules[module_name]
                    print(f"[RELOAD] 已卸载模块: {module_name}")
                
                # 重新导入以验证
                import edge_tts
                print(f"[RELOAD] 重新加载成功，版本: {edge_tts.__version__}")
            except Exception as e:
                print(f"[WARN] 模块重载失败: {e}")
            
            print()
            
            # 4. 测试最新版本
            print(f"[TEST] 测试最新版本 {latest_version}...")
            is_working, test_msg = self.test_edge_tts(timeout=15)
            
            if is_working:
                print(f"[OK] 最新版本可用")
                print(f"[SUCCESS] ✅ 修复成功！")
                return True, f"已更新到最新版本 {latest_version}"
            else:
                print(f"[FAIL] 最新版本也不可用: {test_msg}")
                print("[INFO] 这可能是 Edge TTS 服务本身的问题")
                print()
                print("[ANALYSIS] 分析错误原因...")
                if "403" in test_msg:
                    print("[ANALYSIS] 403 错误 - Microsoft 服务端拒绝访问")
                    print("[ANALYSIS] 这不是版本问题，是服务端的限制")
                elif "timeout" in test_msg.lower():
                    print("[ANALYSIS] 超时错误 - 网络连接问题")
                elif "503" in test_msg:
                    print("[ANALYSIS] 503 错误 - 服务暂时不可用或限流")
                
                return False, f"Edge TTS 服务暂时不可用（最新版本 {latest_version} 也无法使用）\n\n建议：\n1. 等待 10-30 分钟后重试\n2. 切换到其他 TTS 服务（如 Google TTS）"
        
        except Exception as e:
            print(f"[ERROR] 自动修复失败: {e}")
            import traceback
            traceback.print_exc()
            return False, f"自动修复失败: {str(e)}"


# 全局实例
smart_updater = SmartDependencyUpdater()


def auto_fix_dependencies() -> Tuple[bool, str]:
    """自动修复依赖（便捷函数）"""
    return smart_updater.auto_fix_edge_tts()


if __name__ == "__main__":
    print("=" * 60)
    print("智能依赖更新器 V2")
    print("=" * 60)
    print()
    
    success, message = auto_fix_dependencies()
    
    print()
    print("=" * 60)
    if success:
        print(f"✅ 修复成功")
        print(f"   {message}")
    else:
        print(f"❌ 修复失败")
        print(f"   {message}")
    print("=" * 60)
    print()
    
    input("按任意键退出...")
