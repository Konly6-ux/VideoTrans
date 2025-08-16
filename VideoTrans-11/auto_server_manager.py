#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动服务器管理器
统一管理所有程序的服务器启动逻辑，支持主方法（本地服务器）和备用方法（远程服务器）
"""

import os
import sys
import time
import json
import subprocess
import requests
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging

class AutoServerManager:
    """自动服务器管理器"""
    
    def __init__(self, app_name: str = "VideoTrans", base_dir: str = None):
        self.app_name = app_name
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent
        self.config_file = self.base_dir / "server_config.json"
        
        # 服务器进程管理
        self.server_processes = {}
        
        # 日志配置
        self.logger = logging.getLogger(f"{app_name}_ServerManager")
        
        # 加载配置
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """加载服务器配置"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.error(f"加载服务器配置失败: {e}")
        
        # 返回默认配置
        return {
            "servers": {
                "update_server": {
                    "name": "更新服务器",
                    "script": "update_server.py",
                    "port": 8080,
                    "url": "http://localhost:8080",
                    "backup_url": "https://update.videotrans.com",
                    "health_endpoint": "/api/v1/health",
                    "auto_start": True,
                    "startup_timeout": 10,
                    "working_dir": "test_update_server"
                },
                "admin_server": {
                    "name": "管理服务器",
                    "script": "admin_server.py",
                    "port": 8081,
                    "url": "http://localhost:8081",
                    "backup_url": "https://admin.videotrans.com",
                    "health_endpoint": "/api/health",
                    "auto_start": False,
                    "startup_timeout": 10,
                    "working_dir": "admin_tools"
                }
            },
            "connection_strategy": {
                "primary_method": "local_server",  # 主方法：本地服务器
                "backup_method": "remote_server",   # 备用方法：远程服务器
                "retry_attempts": 3,
                "retry_delay": 2,
                "connection_timeout": 5
            },
            "build_config": {
                "server_bundle_dir": "servers",  # 构建后服务器文件目录
                "include_servers": ["update_server", "admin_server"],
                "auto_start_on_build": True
            }
        }
    
    def _save_config(self) -> bool:
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            self.logger.error(f"保存配置失败: {e}")
            return False
    
    def start_server(self, server_name: str) -> bool:
        """启动指定服务器"""
        try:
            server_config = self.config["servers"].get(server_name)
            if not server_config:
                self.logger.error(f"服务器配置不存在: {server_name}")
                return False
            
            # 检查服务器是否已经运行
            if self.is_server_running(server_name):
                self.logger.info(f"[OK] {server_config['name']}已在运行")
                return True
            
            self.logger.info(f"[START] 启动{server_config['name']}...")
            
            # 查找服务器脚本
            working_dir = self.base_dir / server_config.get("working_dir", "")
            server_script = working_dir / server_config["script"]
            
            if not server_script.exists():
                self.logger.warning(f"[WARN] 服务器脚本不存在: {server_script}")
                return False
            
            # 启动服务器进程
            process = subprocess.Popen(
                [sys.executable, str(server_script)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=str(working_dir)
            )
            
            self.server_processes[server_name] = process
            
            # 等待服务器启动
            startup_timeout = server_config.get("startup_timeout", 10)
            for i in range(startup_timeout):
                time.sleep(1)
                if self.is_server_running(server_name):
                    self.logger.info(f"[OK] {server_config['name']}启动成功")
                    return True
            
            self.logger.error(f"[ERROR] {server_config['name']}启动超时")
            self.stop_server(server_name)
            return False
            
        except Exception as e:
            self.logger.error(f"启动服务器失败 {server_name}: {e}")
            return False
    
    def stop_server(self, server_name: str) -> bool:
        """停止指定服务器"""
        try:
            process = self.server_processes.get(server_name)
            if not process:
                return True
            
            server_config = self.config["servers"].get(server_name, {})
            server_display_name = server_config.get("name", server_name)
            
            try:
                process.terminate()
                process.wait(timeout=5)
                self.logger.info(f"[OK] {server_display_name}已停止")
            except subprocess.TimeoutExpired:
                process.kill()
                self.logger.warning(f"[WARN] 强制终止{server_display_name}")
            
            del self.server_processes[server_name]
            return True
            
        except Exception as e:
            self.logger.error(f"停止服务器失败 {server_name}: {e}")
            return False
    
    def is_server_running(self, server_name: str) -> bool:
        """检查服务器是否运行"""
        try:
            server_config = self.config["servers"].get(server_name)
            if not server_config:
                return False
            
            url = server_config["url"] + server_config["health_endpoint"]
            timeout = self.config["connection_strategy"]["connection_timeout"]
            
            response = requests.get(url, timeout=timeout)
            return response.status_code == 200
            
        except Exception:
            return False
    
    def get_server_url(self, server_name: str, use_backup: bool = False) -> Optional[str]:
        """获取服务器URL"""
        server_config = self.config["servers"].get(server_name)
        if not server_config:
            return None
        
        if use_backup:
            return server_config.get("backup_url")
        else:
            return server_config.get("url")
    
    def connect_with_fallback(self, server_name: str, endpoint: str = "") -> Tuple[bool, str, requests.Response]:
        """使用主方法和备用方法连接服务器"""
        strategy = self.config["connection_strategy"]
        retry_attempts = strategy["retry_attempts"]
        retry_delay = strategy["retry_delay"]
        
        # 主方法：本地服务器
        if strategy["primary_method"] == "local_server":
            for attempt in range(retry_attempts):
                try:
                    # 确保本地服务器运行
                    if not self.is_server_running(server_name):
                        self.start_server(server_name)
                    
                    # 尝试连接本地服务器
                    url = self.get_server_url(server_name, use_backup=False) + endpoint
                    response = requests.get(url, timeout=strategy["connection_timeout"])
                    
                    if response.status_code == 200:
                        return True, "local_server", response
                    
                except Exception as e:
                    self.logger.warning(f"本地服务器连接失败 (尝试 {attempt + 1}/{retry_attempts}): {e}")
                    if attempt < retry_attempts - 1:
                        time.sleep(retry_delay)
        
        # 备用方法：远程服务器
        if strategy["backup_method"] == "remote_server":
            try:
                backup_url = self.get_server_url(server_name, use_backup=True)
                if backup_url:
                    url = backup_url + endpoint
                    response = requests.get(url, timeout=strategy["connection_timeout"])
                    
                    if response.status_code == 200:
                        self.logger.info(f"[OK] 使用备用服务器连接成功: {backup_url}")
                        return True, "remote_server", response
                    
            except Exception as e:
                self.logger.error(f"备用服务器连接失败: {e}")
        
        return False, "none", None
    
    def start_all_auto_servers(self) -> Dict[str, bool]:
        """启动所有配置为自动启动的服务器"""
        results = {}
        
        for server_name, server_config in self.config["servers"].items():
            if server_config.get("auto_start", False):
                results[server_name] = self.start_server(server_name)
            else:
                results[server_name] = None  # 未配置自动启动
        
        return results
    
    def stop_all_servers(self) -> Dict[str, bool]:
        """停止所有服务器"""
        results = {}
        
        for server_name in list(self.server_processes.keys()):
            results[server_name] = self.stop_server(server_name)
        
        return results
    
    def get_server_status(self) -> Dict[str, Dict]:
        """获取所有服务器状态"""
        status = {}
        
        for server_name, server_config in self.config["servers"].items():
            status[server_name] = {
                "name": server_config["name"],
                "running": self.is_server_running(server_name),
                "url": server_config["url"],
                "backup_url": server_config.get("backup_url"),
                "auto_start": server_config.get("auto_start", False),
                "process_exists": server_name in self.server_processes
            }
        
        return status
    
    def prepare_build_structure(self, build_dir: Path) -> bool:
        """为构建准备服务器目录结构"""
        try:
            build_config = self.config["build_config"]
            server_bundle_dir = build_dir / build_config["server_bundle_dir"]
            
            # 创建服务器目录
            server_bundle_dir.mkdir(parents=True, exist_ok=True)
            
            # 复制服务器文件
            for server_name in build_config["include_servers"]:
                server_config = self.config["servers"].get(server_name)
                if not server_config:
                    continue
                
                # 源目录
                working_dir = self.base_dir / server_config.get("working_dir", "")
                
                # 目标目录
                target_dir = server_bundle_dir / server_name
                target_dir.mkdir(exist_ok=True)
                
                # 复制服务器脚本和相关文件
                import shutil
                if working_dir.exists():
                    shutil.copytree(working_dir, target_dir, dirs_exist_ok=True)
                    self.logger.info(f"[OK] 复制服务器文件: {server_name}")
            
            # 创建启动脚本
            self._create_server_startup_script(server_bundle_dir)
            
            return True
            
        except Exception as e:
            self.logger.error(f"准备构建结构失败: {e}")
            return False
    
    def _create_server_startup_script(self, server_dir: Path):
        """创建服务器启动脚本"""
        try:
            # Windows批处理脚本
            bat_script = server_dir / "start_servers.bat"
            with open(bat_script, 'w', encoding='utf-8') as f:
                f.write("@echo off\n")
                f.write("echo 启动VideoTrans服务器...\n")
                f.write("\n")
                
                for server_name in self.config["build_config"]["include_servers"]:
                    server_config = self.config["servers"].get(server_name)
                    if server_config and server_config.get("auto_start", False):
                        f.write(f"echo 启动{server_config['name']}...\n")
                        f.write(f"cd {server_name}\n")
                        f.write(f"start /b python {server_config['script']}\n")
                        f.write("cd ..\n")
                        f.write("\n")
                
                f.write("echo 所有服务器启动完成\n")
                f.write("pause\n")
            
            # Python启动脚本
            py_script = server_dir / "start_servers.py"
            with open(py_script, 'w', encoding='utf-8') as f:
                f.write("#!/usr/bin/env python3\n")
                f.write("# -*- coding: utf-8 -*-\n")
                f.write("\"\"\"\n")
                f.write("VideoTrans 服务器启动脚本\n")
                f.write("\"\"\"\n")
                f.write("\n")
                f.write("import sys\n")
                f.write("from pathlib import Path\n")
                f.write("\n")
                f.write("# 添加父目录到路径\n")
                f.write("sys.path.insert(0, str(Path(__file__).parent.parent))\n")
                f.write("\n")
                f.write("from auto_server_manager import AutoServerManager\n")
                f.write("\n")
                f.write("def main():\n")
                f.write("    manager = AutoServerManager()\n")
                f.write("    results = manager.start_all_auto_servers()\n")
                f.write("    \n")
                f.write("    print('服务器启动结果:')\n")
                f.write("    for server, result in results.items():\n")
                f.write("        if result is not None:\n")
                f.write("            status = '成功' if result else '失败'\n")
                f.write("            print(f'  {server}: {status}')\n")
                f.write("\n")
                f.write("if __name__ == '__main__':\n")
                f.write("    main()\n")
            
            self.logger.info("[OK] 服务器启动脚本创建完成")
            
        except Exception as e:
            self.logger.error(f"创建启动脚本失败: {e}")
    
    def __del__(self):
        """析构函数，确保所有服务器进程被清理"""
        self.stop_all_servers()

# 全局服务器管理器实例
_server_manager = None

def get_server_manager() -> AutoServerManager:
    """获取全局服务器管理器实例"""
    global _server_manager
    if _server_manager is None:
        _server_manager = AutoServerManager()
    return _server_manager

def start_server(server_name: str) -> bool:
    """启动指定服务器（便捷函数）"""
    return get_server_manager().start_server(server_name)

def stop_server(server_name: str) -> bool:
    """停止指定服务器（便捷函数）"""
    return get_server_manager().stop_server(server_name)

def connect_with_fallback(server_name: str, endpoint: str = "") -> Tuple[bool, str, requests.Response]:
    """使用主备方法连接服务器（便捷函数）"""
    return get_server_manager().connect_with_fallback(server_name, endpoint)

def main():
    """主函数 - 用于测试"""
    manager = AutoServerManager()
    
    print("[CONFIG] VideoTrans 自动服务器管理器")
    print("=" * 50)
    
    # 显示服务器状态
    status = manager.get_server_status()
    print("\n[STATS] 服务器状态:")
    for server_name, info in status.items():
        running_status = "[OK] 运行中" if info["running"] else "[ERROR] 未运行"
        print(f"  {info['name']}: {running_status}")
        print(f"    URL: {info['url']}")
        if info['backup_url']:
            print(f"    备用URL: {info['backup_url']}")
    
    # 启动自动启动的服务器
    print("\n[START] 启动自动启动服务器...")
    results = manager.start_all_auto_servers()
    
    for server_name, result in results.items():
        if result is not None:
            status_text = "成功" if result else "失败"
            print(f"  {server_name}: {status_text}")
    
    print("\n[OK] 服务器管理器测试完成")

if __name__ == '__main__':
    main()