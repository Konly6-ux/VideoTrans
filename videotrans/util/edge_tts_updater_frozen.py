#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 更新器 - 打包环境专用
直接下载并替换文件，不依赖 pip
"""

import sys
import os
import tempfile
import shutil
import zipfile
from typing import Tuple
import urllib.request
import json


class EdgeTTSUpdaterFrozen:
    """打包环境专用的 Edge TTS 更新器"""
    
    def __init__(self):
        self.is_frozen = getattr(sys, 'frozen', False)
    
    def get_latest_version_from_pypi(self) -> str:
        """从 PyPI 获取最新版本"""
        try:
            url = "https://pypi.org/pypi/edge-tts/json"
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode())
                return data['info']['version']
        except Exception as e:
            print(f"[ERROR] 获取最新版本失败: {e}")
            return None
    
    def download_package(self, version: str) -> Tuple[bool, str]:
        """下载指定版本的 edge-tts 包"""
        try:
            # 从 PyPI 下载 wheel 文件
            url = f"https://pypi.tuna.tsinghua.edu.cn/packages/py3/e/edge-tts/edge_tts-{version}-py3-none-any.whl"
            
            print(f"[DOWNLOAD] 下载 URL: {url}")
            
            # 下载到临时文件
            temp_file = tempfile.NamedTemporaryFile(suffix='.whl', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            print(f"[DOWNLOAD] 下载中...")
            urllib.request.urlretrieve(url, temp_path)
            
            file_size = os.path.getsize(temp_path)
            print(f"[DOWNLOAD] 下载完成: {file_size} 字节")
            
            return True, temp_path
        
        except Exception as e:
            print(f"[ERROR] 下载失败: {e}")
            return False, str(e)
    
    def extract_and_install(self, whl_path: str) -> Tuple[bool, str]:
        """解压并安装到 EXE 目录"""
        try:
            if not self.is_frozen:
                return False, "非打包环境，请使用标准更新器"
            
            # 获取 EXE 目录
            exe_dir = os.path.dirname(sys.executable)
            target_dir = os.path.join(exe_dir, 'site-packages')
            
            print(f"[INSTALL] EXE 目录: {exe_dir}")
            print(f"[INSTALL] 目标目录: {target_dir}")
            
            # 创建目标目录
            os.makedirs(target_dir, exist_ok=True)
            
            # 解压 wheel 文件
            print(f"[INSTALL] 解压中...")
            with zipfile.ZipFile(whl_path, 'r') as zip_ref:
                # 只解压 edge_tts 目录
                for member in zip_ref.namelist():
                    if member.startswith('edge_tts/'):
                        zip_ref.extract(member, target_dir)
                        print(f"[INSTALL] 解压: {member}")
            
            # 添加到 sys.path
            if target_dir not in sys.path:
                sys.path.insert(0, target_dir)
                print(f"[INSTALL] 已添加到 sys.path[0]")
            else:
                sys.path.remove(target_dir)
                sys.path.insert(0, target_dir)
                print(f"[INSTALL] 已调整到 sys.path[0]")
            
            # 验证安装
            edge_tts_dir = os.path.join(target_dir, 'edge_tts')
            if os.path.exists(edge_tts_dir):
                print(f"[OK] 安装成功: {edge_tts_dir}")
                return True, edge_tts_dir
            else:
                return False, "安装目录不存在"
        
        except Exception as e:
            print(f"[ERROR] 安装失败: {e}")
            import traceback
            traceback.print_exc()
            return False, str(e)
    
    def update_edge_tts(self, version: str = None) -> Tuple[bool, str]:
        """更新 edge-tts 到指定版本"""
        try:
            # 1. 获取版本
            if not version:
                print("[STEP 1] 获取最新版本...")
                version = self.get_latest_version_from_pypi()
                if not version:
                    return False, "无法获取最新版本"
            
            print(f"[STEP 1] 目标版本: {version}")
            
            # 2. 下载包
            print(f"[STEP 2] 下载 edge-tts {version}...")
            success, result = self.download_package(version)
            if not success:
                return False, f"下载失败: {result}"
            
            whl_path = result
            print(f"[STEP 2] 下载成功: {whl_path}")
            
            # 3. 解压并安装
            print(f"[STEP 3] 安装到 EXE 目录...")
            success, result = self.extract_and_install(whl_path)
            
            # 清理临时文件
            try:
                os.remove(whl_path)
                print(f"[CLEANUP] 已删除临时文件")
            except:
                pass
            
            if not success:
                return False, f"安装失败: {result}"
            
            print(f"[STEP 3] 安装成功: {result}")
            
            # 4. 重新加载模块
            print(f"[STEP 4] 重新加载模块...")
            modules_to_remove = [key for key in sys.modules.keys() if key.startswith('edge_tts')]
            for module_name in modules_to_remove:
                del sys.modules[module_name]
                print(f"[RELOAD] 已卸载: {module_name}")
            
            # 5. 验证
            print(f"[STEP 5] 验证安装...")
            try:
                import edge_tts
                actual_version = edge_tts.__version__
                print(f"[VERIFY] 实际版本: {actual_version}")
                print(f"[VERIFY] 模块路径: {edge_tts.__file__}")
                
                if actual_version == version:
                    print(f"[SUCCESS] 版本验证成功！")
                    return True, f"已更新到版本 {version}"
                else:
                    print(f"[WARN] 版本不匹配: 期望 {version}, 实际 {actual_version}")
                    return False, f"版本不匹配: 期望 {version}, 实际 {actual_version}"
            
            except Exception as e:
                print(f"[ERROR] 验证失败: {e}")
                return False, f"验证失败: {str(e)}"
        
        except Exception as e:
            print(f"[ERROR] 更新失败: {e}")
            import traceback
            traceback.print_exc()
            return False, f"更新失败: {str(e)}"


# 全局实例
frozen_updater = EdgeTTSUpdaterFrozen()


if __name__ == "__main__":
    print("=" * 80)
    print("Edge TTS 打包环境更新器测试")
    print("=" * 80)
    print()
    
    # 模拟打包环境
    if not getattr(sys, 'frozen', False):
        print("[TEST] 模拟打包环境")
        sys.frozen = True
    
    success, message = frozen_updater.update_edge_tts("7.2.7")
    
    print()
    print("=" * 80)
    if success:
        print(f"✅ 更新成功: {message}")
    else:
        print(f"❌ 更新失败: {message}")
    print("=" * 80)
