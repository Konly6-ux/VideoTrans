#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 本地服务器管理器
自动启动和管理本地授权服务器
"""

import os
import sys
import time
import threading
import subprocess
import logging
import requests
import sys
import time
from pathlib import Path
from typing import Optional

class LocalServerManager:
    """本地服务器管理器"""
    
    def __init__(self):
        self.server_process: Optional[subprocess.Popen] = None
        self.server_url = "http://localhost:5000"
        self.server_port = 5000
        self.is_running = False
        self.logger = self._setup_logger()
        
        # 获取服务器脚本路径
        self.server_script = self._find_server_script()
        
    def _setup_logger(self):
        """设置日志"""
        logger = logging.getLogger('LocalServerManager')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
        
    def _find_server_script(self) -> Optional[Path]:
        """查找服务器脚本文件"""
        # 可能的服务器脚本位置
        possible_paths = [
            # 开发环境
            Path("deployment/server/app_local.py"),
            # 打包后的环境
            Path("_internal/deployment/server/app_local.py"),
            # 相对于当前文件的路径
            Path(__file__).parent.parent.parent / "deployment/server/app_local.py",
            Path(__file__).parent.parent.parent / "installer_package/VideoTrans/_internal/deployment/server/app_local.py"
        ]
        
        for path in possible_paths:
            if path.exists():
                self.logger.info(f"找到服务器脚本: {path}")
                return path.resolve()
                
        self.logger.error("未找到服务器脚本文件")
        return None
        
    def is_server_running(self) -> bool:
        """检查服务器是否正在运行"""
        try:
            response = requests.get(f"{self.server_url}/api/v1/health", timeout=2)
            return response.status_code == 200
        except:
            return False
            
    def start_server(self, max_retries=3) -> bool:
        """启动本地服务器
        
        Args:
            max_retries: 最大重试次数
            
        Returns:
            bool: 启动是否成功
        """
        if self.is_server_running():
            print("[OK] 本地服务器已在运行")
            self.is_running = True
            return True
            
        if not self.server_script:
            self.logger.error("无法启动服务器：未找到服务器脚本")
            return False
        
        for retry in range(max_retries):
            if retry > 0:
                print(f"[REFRESH] 第 {retry + 1} 次重试启动服务器...")
                time.sleep(2)  # 重试前等待2秒
            
            try:
                print("[START] 正在启动本地授权服务器...")
                
                # 启动服务器进程
                self.server_process = subprocess.Popen(
                    [sys.executable, str(self.server_script)],
                    cwd=str(self.server_script.parent),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                )
                
                print(f"📋 服务器进程ID: {self.server_process.pid}")
                
                # 等待服务器启动（最多20秒，增加等待时间）
                print("⏳ 等待服务器启动...")
                startup_success = False
                process_exited = False
                
                for i in range(20):
                    time.sleep(1)
                    
                    # 检查进程是否退出
                    poll_result = self.server_process.poll()
                    if poll_result is not None:
                        process_exited = True
                        # 进程退出了，但先检查服务器是否已经成功启动
                        if self.is_server_running():
                            print(f"[OK] 服务器启动成功 (进程已退出但服务正常运行，耗时 {i+1} 秒)")
                            startup_success = True
                            break
                        else:
                            # 进程退出且服务器未运行，获取错误信息
                            try:
                                stdout, stderr = self.server_process.communicate(timeout=5)
                                print(f"[ERROR] 服务器进程退出，退出码: {poll_result}")
                                if stdout:
                                    stdout_text = stdout.decode('utf-8', errors='ignore').strip()
                                    if stdout_text:
                                        print(f"标准输出: {stdout_text}")
                                if stderr:
                                    stderr_text = stderr.decode('utf-8', errors='ignore').strip()
                                    if stderr_text:
                                        print(f"错误输出: {stderr_text}")
                            except subprocess.TimeoutExpired:
                                print("[ERROR] 获取进程输出超时")
                            break
                    
                    # 检查服务器是否响应
                    if self.is_server_running():
                        print(f"[OK] 服务器启动成功 (耗时 {i+1} 秒)")
                        startup_success = True
                        break
                    
                    if i % 5 == 4:  # 每5秒显示一次进度
                        print(f"⏳ 等待中... ({i+1}/20)")
                
                if startup_success:
                    self.is_running = True
                    self.logger.info(f"本地授权服务器启动成功 ({self.server_url})")
                    return True
                
                if not process_exited:
                    print("[ERROR] 服务器启动超时，进程仍在运行但无响应")
                    # 尝试终止无响应的进程
                    try:
                        self.server_process.terminate()
                        self.server_process.wait(timeout=5)
                    except:
                        try:
                            self.server_process.kill()
                        except:
                            pass
                else:
                    print("[ERROR] 服务器进程启动失败")
                
                # 诊断可能的问题
                self._diagnose_startup_failure()
                
            except Exception as e:
                print(f"[ERROR] 启动服务器时发生异常: {e}")
                import traceback
                print(f"详细错误: {traceback.format_exc()}")
        
        print(f"[ERROR] 经过 {max_retries} 次重试后，服务器启动失败")
        return False
            
    def _diagnose_startup_failure(self):
        """诊断服务器启动失败的可能原因"""
        print("\n[SEARCH] 诊断服务器启动失败原因:")
        
        # 检查端口占用
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', 5000))
            sock.close()
            if result == 0:
                print("  [WARN] 端口5000可能被其他程序占用")
            else:
                print("  [OK] 端口5000未被占用")
        except Exception as e:
            print(f"  ❓ 端口检查失败: {e}")
        
        # 检查服务器脚本文件
        if not self.server_script.exists():
            print(f"  [ERROR] 服务器脚本文件不存在: {self.server_script}")
        else:
            print(f"  [OK] 服务器脚本文件存在: {self.server_script}")
        
        # 检查Python环境
        try:
            import flask
            print(f"  [OK] Flask已安装: {flask.__version__}")
        except ImportError:
            print("  [ERROR] Flask未安装")
        
        # 检查数据库文件
        db_path = self.server_script.parent / "videotrans_local.db"
        if db_path.exists():
            print(f"  [OK] 数据库文件存在: {db_path}")
        else:
            print(f"  [WARN] 数据库文件不存在: {db_path}")
        
        print("\n[TIP] 建议解决方案:")
        print("  1. 检查是否有其他程序占用端口5000")
        print("  2. 确保Flask等依赖已正确安装")
        print("  3. 检查服务器脚本文件权限")
        print("  4. 查看详细的错误输出信息")
    
    def stop_server(self):
        """停止本地服务器"""
        if self.server_process:
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=5)
                print("[OK] 服务器已停止")
            except subprocess.TimeoutExpired:
                self.server_process.kill()
                print("[WARN] 强制终止服务器进程")
            except Exception as e:
                print(f"[WARN] 停止服务器时出错: {e}")
            finally:
                self.server_process = None
                self.is_running = False
                
    def ensure_server_running(self) -> bool:
        """确保服务器正在运行"""
        if not self.is_server_running():
            return self.start_server()
        return True
        
    def get_server_status(self) -> dict:
        """获取服务器状态"""
        return {
            'running': self.is_server_running(),
            'url': self.server_url,
            'process_alive': self.server_process is not None and self.server_process.poll() is None
        }
        
    def __del__(self):
        """析构函数，确保服务器进程被清理"""
        if hasattr(self, 'server_process') and self.server_process:
            try:
                self.server_process.terminate()
            except:
                pass

# 全局服务器管理器实例
_server_manager = None

def get_server_manager() -> LocalServerManager:
    """获取全局服务器管理器实例"""
    global _server_manager
    if _server_manager is None:
        _server_manager = LocalServerManager()
    return _server_manager

def start_local_server() -> bool:
    """启动本地服务器（便捷函数）"""
    manager = get_server_manager()
    return manager.start_server()

def stop_local_server():
    """停止本地服务器（便捷函数）"""
    manager = get_server_manager()
    manager.stop_server()

def ensure_local_server() -> bool:
    """确保本地服务器运行（便捷函数）"""
    manager = get_server_manager()
    return manager.ensure_server_running()

if __name__ == "__main__":
    # 测试服务器管理器
    manager = LocalServerManager()
    
    print("测试本地服务器管理器...")
    
    # 启动服务器
    if manager.start_server():
        print("[OK] 服务器启动成功")
        
        # 检查状态
        status = manager.get_server_status()
        print(f"服务器状态: {status}")
        
        # 等待一段时间
        time.sleep(2)
        
        # 停止服务器
        manager.stop_server()
        print("[OK] 服务器已停止")
    else:
        print("[ERROR] 服务器启动失败")