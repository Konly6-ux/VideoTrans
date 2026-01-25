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
        """安装指定版本的包"""
        try:
            if version:
                package_spec = f"{package_name}=={version}"
                print(f"[INSTALL] 安装 {package_spec}...")
            else:
                package_spec = package_name
                print(f"[INSTALL] 安装最新版 {package_name}...")
            
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package_spec,
                 "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
                 "--upgrade", "--quiet", "--disable-pip-version-check"],
                capture_output=True, text=True, timeout=120,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            if result.returncode == 0:
                print(f"[OK] 安装成功")
                
                # 重新加载模块
                if package_name.replace('-', '_') in sys.modules:
                    try:
                        del sys.modules[package_name.replace('-', '_')]
                    except:
                        pass
                
                return True, f"安装成功: {package_spec}"
            else:
                error_msg = result.stderr or result.stdout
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
            
            # 如果最新版本就是当前版本，说明服务本身有问题
            if latest_version == current_version:
                print(f"[WARN] 当前已是最新版本 {latest_version}，但服务不可用")
                print("[INFO] 这可能是 Edge TTS 服务本身的问题")
                return False, f"Edge TTS 服务暂时不可用（已是最新版本 {latest_version}）\n\n建议：\n1. 等待 10-30 分钟后重试\n2. 切换到其他 TTS 服务（如 Google TTS）"
            
            print()
            
            # 3. 安装最新版本
            print(f"[FIX] 安装最新版本 {latest_version}...")
            install_success, install_msg = self.install_package("edge-tts", latest_version)
            
            if not install_success:
                return False, f"安装失败: {install_msg}"
            
            print()
            
            # 4. 测试最新版本
            print(f"[TEST] 测试最新版本 {latest_version}...")
            is_working, test_msg = self.test_edge_tts(timeout=10)
            
            if is_working:
                print(f"[OK] 最新版本可用")
                return True, f"已更新到最新版本 {latest_version}"
            else:
                print(f"[FAIL] 最新版本也不可用: {test_msg}")
                print("[INFO] 这可能是 Edge TTS 服务本身的问题")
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
