#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 版本管理器
自动检测、测试和更新 edge-tts 库版本，确保长期可用性

Edge TTS 定期失效的原因：
1. 微软会定期更新 WebSocket API 的认证 Token
2. 微软会更新 SEC-MS-GEC 版本验证
3. 微软会更改 API 端点
4. edge-tts 库新版本可能使用不稳定的新端点

解决方案：
1. 维护已知可用版本列表
2. 自动测试当前版本是否可用
3. 如果不可用，自动降级到已知可用版本
4. 定期检查是否有新的稳定版本
"""

import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple, List
import importlib

# 已知稳定版本列表（按优先级排序）
# 这些版本经过测试，确认可用
KNOWN_STABLE_VERSIONS = [
    "7.2.7",   # 最新稳定版本（2026-01-21 测试通过）
    "7.2.6",   # 备用版本
    "7.2.5",   # 备用版本
    "6.1.19",  # 旧版本（已失效，2026-01-21 开始返回 403）
    "6.1.18",
]

# 已知有问题的版本
KNOWN_BROKEN_VERSIONS = [
    "7.2.4",   # 使用新端点但不稳定
    "7.2.3",   # 使用新端点 api.msedgeservices.com，返回 403
    "7.2.2",
    "7.2.1",
    "7.2.0",
    "7.1.0",
    "7.0.2",
    "7.0.1",
    "7.0.0",
]

# 配置文件路径（兼容打包环境）
def _get_config_dir():
    """获取配置目录（兼容打包环境）"""
    try:
        if getattr(sys, 'frozen', False):
            # 打包环境
            base_dir = Path(sys.executable).parent
            internal_dir = base_dir / '_internal'
            base_dir = internal_dir if internal_dir.exists() else base_dir
        else:
            # 开发环境
            base_dir = Path(__file__).parent.parent.parent
        
        config_dir = base_dir / "cache"
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir
    except Exception:
        return Path.cwd() / "cache"

CONFIG_DIR = _get_config_dir()
VERSION_CONFIG_FILE = CONFIG_DIR / "edge_tts_version_config.json"

# 云端配置 URL（可选，用于远程更新推荐版本）
CLOUD_CONFIG_URL = None  # 设置为你的服务器地址，如 "https://your-server.com/edge_tts_config.json"


class EdgeTTSVersionManager:
    """Edge TTS 版本管理器"""
    
    def __init__(self):
        self.config = self._load_config()
        self._current_version = None
        self._last_check = None
        self._is_working = None
    
    def _load_config(self) -> dict:
        """加载配置"""
        default_config = {
            "last_working_version": "7.2.7",  # 更新为最新可用版本
            "last_check_time": None,
            "check_interval_hours": 24,
            "auto_update_enabled": True,
            "preferred_version": None,
            "cloud_stable_versions": None,
            "cloud_broken_versions": None,
        }
        
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            if VERSION_CONFIG_FILE.exists():
                with open(VERSION_CONFIG_FILE, 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                    default_config.update(saved_config)
        except Exception:
            pass
        
        return default_config
    
    def _fetch_cloud_config(self) -> Optional[dict]:
        """从云端获取最新配置（可选功能）"""
        if not CLOUD_CONFIG_URL:
            return None
        
        try:
            import requests
            response = requests.get(CLOUD_CONFIG_URL, timeout=10)
            if response.status_code == 200:
                cloud_config = response.json()
                # 更新本地配置
                if 'stable_versions' in cloud_config:
                    self.config['cloud_stable_versions'] = cloud_config['stable_versions']
                if 'broken_versions' in cloud_config:
                    self.config['cloud_broken_versions'] = cloud_config['broken_versions']
                self._save_config()
                return cloud_config
        except Exception as e:
            print(f"[EDGE_TTS] 获取云端配置失败: {e}")
        
        return None
    
    def get_stable_versions(self) -> List[str]:
        """获取稳定版本列表（优先使用云端配置）"""
        cloud_versions = self.config.get('cloud_stable_versions')
        if cloud_versions and isinstance(cloud_versions, list):
            return cloud_versions
        return KNOWN_STABLE_VERSIONS
    
    def get_broken_versions(self) -> List[str]:
        """获取问题版本列表（优先使用云端配置）"""
        cloud_versions = self.config.get('cloud_broken_versions')
        if cloud_versions and isinstance(cloud_versions, list):
            return cloud_versions
        return KNOWN_BROKEN_VERSIONS
    
    def _save_config(self):
        """保存配置"""
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            with open(VERSION_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[WARN] 保存 Edge TTS 版本配置失败: {e}")
    
    def get_current_version(self) -> Optional[str]:
        """获取当前安装的 edge-tts 版本"""
        if self._current_version:
            return self._current_version
        
        try:
            import edge_tts
            self._current_version = edge_tts.__version__
            return self._current_version
        except ImportError:
            return None
        except AttributeError:
            # 尝试从 pip 获取
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "show", "edge-tts"],
                    capture_output=True, text=True, timeout=30
                )
                for line in result.stdout.split('\n'):
                    if line.startswith('Version:'):
                        self._current_version = line.split(':')[1].strip()
                        return self._current_version
            except Exception:
                pass
        return None
    
    async def test_edge_tts(self, timeout: int = 15) -> bool:
        """测试 edge-tts 是否可用"""
        try:
            # 清除代理
            for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
                os.environ.pop(k, None)
            os.environ['NO_PROXY'] = '*'
            
            # 重新导入以获取最新版本
            if 'edge_tts' in sys.modules:
                importlib.reload(sys.modules['edge_tts'])
            
            import edge_tts
            
            # 测试语音合成
            communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
            
            # 使用临时文件测试
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                temp_file = f.name
            
            try:
                await asyncio.wait_for(communicate.save(temp_file), timeout=timeout)
                
                # 检查文件是否有效
                if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                    return True
            finally:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            
            return False
            
        except Exception as e:
            print(f"[EDGE_TTS_TEST] 测试失败: {e}")
            return False
    
    def test_edge_tts_sync(self, timeout: int = 15) -> bool:
        """同步测试 edge-tts 是否可用"""
        try:
            return asyncio.run(self.test_edge_tts(timeout))
        except Exception:
            return False
    
    def install_version(self, version: str) -> bool:
        """安装指定版本的 edge-tts"""
        try:
            print(f"[EDGE_TTS] 正在安装 edge-tts=={version}...")
            
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", f"edge-tts=={version}",
                 "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
                 "--quiet", "--disable-pip-version-check"],
                capture_output=True, text=True, timeout=120
            )
            
            if result.returncode == 0:
                print(f"[EDGE_TTS] 成功安装 edge-tts=={version}")
                self._current_version = version
                
                # 重新加载模块
                if 'edge_tts' in sys.modules:
                    del sys.modules['edge_tts']
                
                return True
            else:
                print(f"[EDGE_TTS] 安装失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"[EDGE_TTS] 安装异常: {e}")
            return False
    
    def find_working_version(self) -> Optional[str]:
        """查找可用的 edge-tts 版本"""
        current = self.get_current_version()
        stable_versions = self.get_stable_versions()
        broken_versions = self.get_broken_versions()
        
        # 尝试获取云端配置
        self._fetch_cloud_config()
        
        # 首先测试当前版本
        if current and current not in broken_versions:
            print(f"[EDGE_TTS] 测试当前版本 {current}...")
            if self.test_edge_tts_sync():
                print(f"[EDGE_TTS] 当前版本 {current} 可用")
                self.config["last_working_version"] = current
                self._save_config()
                return current
        
        # 测试已知稳定版本
        for version in stable_versions:
            if version == current:
                continue  # 已经测试过了
            
            print(f"[EDGE_TTS] 尝试版本 {version}...")
            if self.install_version(version):
                if self.test_edge_tts_sync():
                    print(f"[EDGE_TTS] 版本 {version} 可用")
                    self.config["last_working_version"] = version
                    self._save_config()
                    return version
        
        print("[EDGE_TTS] 未找到可用版本")
        return None
    
    def ensure_working_version(self) -> Tuple[bool, str]:
        """确保 edge-tts 可用，返回 (是否成功, 版本号或错误信息)"""
        try:
            current = self.get_current_version()
            broken_versions = self.get_broken_versions()
            
            # 检查是否需要更新
            should_check = True
            if self.config.get("last_check_time"):
                try:
                    last_check = datetime.fromisoformat(self.config["last_check_time"])
                    interval = timedelta(hours=self.config.get("check_interval_hours", 24))
                    should_check = datetime.now() - last_check > interval
                except Exception:
                    pass
            
            # 如果当前版本在已知问题列表中，强制检查
            if current in broken_versions:
                should_check = True
                print(f"[EDGE_TTS] 当前版本 {current} 已知有问题，需要降级")
            
            if not should_check and current:
                # 使用上次已知可用的版本
                last_working = self.config.get("last_working_version")
                if last_working and last_working == current:
                    return True, current
            
            # 更新检查时间
            self.config["last_check_time"] = datetime.now().isoformat()
            self._save_config()
            
            # 查找可用版本
            working_version = self.find_working_version()
            
            if working_version:
                return True, working_version
            else:
                return False, "未找到可用的 edge-tts 版本"
                
        except Exception as e:
            return False, f"版本检查失败: {e}"
    
    def quick_fix(self) -> Tuple[bool, str]:
        """快速修复：直接安装推荐的稳定版本"""
        recommended = self.get_stable_versions()[0] if self.get_stable_versions() else "7.2.7"
        print(f"[EDGE_TTS] 快速修复：安装推荐版本 {recommended}")
        
        if self.install_version(recommended):
            if self.test_edge_tts_sync():
                self.config["last_working_version"] = recommended
                self.config["last_check_time"] = datetime.now().isoformat()
                self._save_config()
                return True, f"修复成功，已安装 edge-tts=={recommended}"
            else:
                return False, f"安装成功但测试失败"
        else:
            return False, f"安装 edge-tts=={recommended} 失败"
    
    def get_status(self) -> dict:
        """获取当前状态"""
        return {
            "current_version": self.get_current_version(),
            "last_working_version": self.config.get("last_working_version"),
            "last_check_time": self.config.get("last_check_time"),
            "known_stable_versions": self.get_stable_versions(),
            "known_broken_versions": self.get_broken_versions(),
            "config_dir": str(CONFIG_DIR),
        }


# 全局实例
edge_tts_version_manager = EdgeTTSVersionManager()


def ensure_edge_tts_available() -> Tuple[bool, str]:
    """确保 edge-tts 可用的便捷函数"""
    return edge_tts_version_manager.ensure_working_version()


def get_edge_tts_status() -> dict:
    """获取 edge-tts 状态的便捷函数"""
    return edge_tts_version_manager.get_status()


def quick_fix_edge_tts() -> Tuple[bool, str]:
    """快速修复 edge-tts 的便捷函数"""
    return edge_tts_version_manager.quick_fix()


# 打包环境下的自动修复入口
if __name__ == "__main__":
    print("=" * 50)
    print("Edge TTS 版本管理器")
    print("=" * 50)
    
    status = get_edge_tts_status()
    print(f"\n当前状态:")
    print(f"  当前版本: {status['current_version']}")
    print(f"  上次可用版本: {status['last_working_version']}")
    print(f"  稳定版本列表: {status['known_stable_versions']}")
    
    print(f"\n正在检查 Edge TTS 可用性...")
    success, message = ensure_edge_tts_available()
    
    if success:
        print(f"\n✅ Edge TTS 可用: {message}")
    else:
        print(f"\n❌ Edge TTS 不可用: {message}")
        print(f"\n尝试快速修复...")
        success, message = quick_fix_edge_tts()
        if success:
            print(f"✅ {message}")
        else:
            print(f"❌ {message}")
