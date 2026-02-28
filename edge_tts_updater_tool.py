#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 更新工具（开发者专用）
用于在开发环境中更新 edge-tts 到最新版本
"""

import sys
import os
import subprocess
import asyncio
import tempfile
from pathlib import Path
from datetime import datetime
from typing import Tuple, Optional

class EdgeTTSUpdaterTool:
    """Edge TTS 更新工具"""
    
    def __init__(self):
        self.log_file = "edge_tts_updater.log"
        
    def log(self, message: str):
        """记录日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        print(log_message)
        
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_message + '\n')
        except Exception:
            pass
    
    def get_current_version(self) -> Optional[str]:
        """获取当前安装的 edge-tts 版本"""
        try:
            import edge_tts
            return edge_tts.__version__
        except ImportError:
            return None
        except AttributeError:
            try:
                from importlib.metadata import version
                return version('edge-tts')
            except Exception:
                return "Unknown"
    
    def get_latest_version_from_pypi(self) -> Optional[str]:
        """从 PyPI 获取最新版本"""
        try:
            import requests
            
            mirrors = [
                'https://pypi.org/pypi/edge-tts/json',
                'https://pypi.tuna.tsinghua.edu.cn/pypi/edge-tts/json',
            ]
            
            for mirror in mirrors:
                try:
                    response = requests.get(mirror, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        latest = data['info']['version']
                        self.log(f"从 {mirror} 获取到最新版本: {latest}")
                        return latest
                except Exception as e:
                    self.log(f"从 {mirror} 获取失败: {e}")
                    continue
            
            return None
            
        except ImportError:
            self.log("requests 库不可用，尝试使用 pip")
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "index", "versions", "edge-tts"],
                    capture_output=True, text=True, timeout=30
                )
                
                if result.returncode == 0:
                    import re
                    match = re.search(r'\(([0-9.]+)\)', result.stdout)
                    if match:
                        latest = match.group(1)
                        self.log(f"通过 pip 获取到最新版本: {latest}")
                        return latest
            except Exception as e:
                self.log(f"通过 pip 获取失败: {e}")
            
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
            elif "No module named" in error_msg:
                return False, f"模块导入失败: {error_msg[:100]}"
            return False, f"测试失败: {error_msg[:100]}"
    
    def test_edge_tts(self, timeout: int = 10) -> Tuple[bool, str]:
        """同步测试 Edge TTS 是否可用"""
        try:
            return asyncio.run(self.test_edge_tts_async(timeout))
        except Exception as e:
            return False, f"测试异常: {str(e)}"
    
    def install_edge_tts(self, version: Optional[str] = None) -> Tuple[bool, str]:
        """安装指定版本的 edge-tts"""
        try:
            if version:
                package_spec = f"edge-tts=={version}"
            else:
                package_spec = "edge-tts"
            
            self.log(f"开始安装: {package_spec}")
            
            cmd = [
                sys.executable, "-m", "pip", "install", package_spec,
                "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
                "--upgrade", "--force-reinstall"
            ]
            
            self.log(f"执行命令: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True, text=True, timeout=120
            )
            
            self.log(f"返回码: {result.returncode}")
            
            if result.stdout:
                self.log(f"stdout: {result.stdout}")
            
            if result.stderr:
                self.log(f"stderr: {result.stderr}")
            
            if result.returncode == 0:
                self.log("安装成功")
                return True, "安装成功"
            else:
                error_msg = result.stderr or result.stdout
                self.log(f"安装失败: {error_msg}")
                return False, f"安装失败: {error_msg[:100]}"
        
        except Exception as e:
            self.log(f"安装异常: {e}")
            return False, f"安装异常: {str(e)}"
    
    def run_update(self):
        """运行更新流程"""
        print("=" * 70)
        print("Edge TTS 更新工具（开发者专用）")
        print("=" * 70)
        print()
        
        # 1. 检查当前版本
        self.log("检查当前版本...")
        current_version = self.get_current_version()
        
        if current_version:
            self.log(f"当前版本: {current_version}")
            print(f"✅ 当前版本: {current_version}")
        else:
            self.log("未安装 edge-tts")
            print("⚠️ 未安装 edge-tts")
        
        print()
        
        # 2. 测试当前版本
        if current_version:
            self.log("测试当前版本...")
            print("🔍 测试当前版本...")
            
            is_working, test_msg = self.test_edge_tts(timeout=10)
            
            if is_working:
                self.log(f"当前版本可用: {test_msg}")
                print(f"✅ 当前版本可用")
                print()
                
                # 询问是否继续更新
                choice = input("当前版本可用，是否仍要更新到最新版本？(y/n): ").strip().lower()
                if choice != 'y':
                    self.log("用户取消更新")
                    print("已取消更新")
                    return
            else:
                self.log(f"当前版本不可用: {test_msg}")
                print(f"❌ 当前版本不可用: {test_msg}")
        
        print()
        
        # 3. 获取最新版本
        self.log("获取最新版本...")
        print("🌐 获取最新版本...")
        
        latest_version = self.get_latest_version_from_pypi()
        
        if not latest_version:
            self.log("无法获取最新版本")
            print("❌ 无法获取最新版本")
            return
        
        self.log(f"最新版本: {latest_version}")
        print(f"✅ 最新版本: {latest_version}")
        print()
        
        # 4. 安装最新版本
        self.log(f"安装最新版本: {latest_version}")
        print(f"📦 安装最新版本: {latest_version}")
        print("⏳ 请稍候...")
        
        success, message = self.install_edge_tts(latest_version)
        
        if not success:
            self.log(f"安装失败: {message}")
            print(f"❌ 安装失败: {message}")
            return
        
        print(f"✅ 安装成功")
        print()
        
        # 5. 测试新版本
        self.log("测试新版本...")
        print("🔍 测试新版本...")
        
        is_working, test_msg = self.test_edge_tts(timeout=15)
        
        if is_working:
            self.log(f"新版本可用: {test_msg}")
            print(f"✅ 新版本可用")
            print()
            print("=" * 70)
            print("🎉 更新成功！")
            print(f"   当前版本: {latest_version}")
            print("=" * 70)
        else:
            self.log(f"新版本不可用: {test_msg}")
            print(f"❌ 新版本不可用: {test_msg}")
            print()
            print("⚠️ 这可能是 Edge TTS 服务本身的问题")
            print("💡 建议：等待一段时间后重试")


def main():
    """主函数"""
    updater = EdgeTTSUpdaterTool()
    
    try:
        updater.run_update()
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断")
    except Exception as e:
        print(f"\n\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    input("按回车键退出...")


if __name__ == "__main__":
    main()
