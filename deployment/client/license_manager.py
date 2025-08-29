#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版 - 客户端卡密管理器
作者: AI Assistant
版本: 1.0
"""

import os
import sys
import json
import hashlib
import requests
import platform
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
import winreg
import uuid
from cryptography.fernet import Fernet
import base64

class LicenseManager:
    """卡密管理器"""
    
    def __init__(self):
        self.server_url = "http://47.120.59.48:5000"  # 服务器地址
        self.software_version = "1.0"
        self.cache_file = self._get_cache_path()
        self.encryption_key = self._get_encryption_key()
        
    def _get_cache_path(self):
        """获取缓存文件路径（相对程序目录）"""
        try:
            if getattr(sys, 'frozen', False):
                base_dir = Path(sys.executable).parent
                internal_dir = base_dir / '_internal'
                base_dir = internal_dir if internal_dir.exists() else base_dir
            else:
                base_dir = Path(__file__).resolve().parents[2]

            cache_dir = base_dir / 'mimi_custom' / 'license'
            cache_dir.mkdir(parents=True, exist_ok=True)
            return cache_dir / 'license_cache.dat'
        except Exception:
            fallback = Path.cwd() / 'mimi_custom' / 'license'
            fallback.mkdir(parents=True, exist_ok=True)
            return fallback / 'license_cache.dat'
    
    def _get_encryption_key(self):
        """获取加密密钥"""
        # 基于硬件信息生成固定密钥
        hardware_info = self._get_hardware_info()
        key_string = f"MYK_{hardware_info.get('cpu', '')}_{hardware_info.get('motherboard', '')}"
        key_hash = hashlib.sha256(key_string.encode()).digest()
        return base64.urlsafe_b64encode(key_hash)
    
    def _encrypt_data(self, data):
        """加密数据"""
        try:
            f = Fernet(self.encryption_key)
            json_data = json.dumps(data)
            return f.encrypt(json_data.encode())
        except:
            return None
    
    def _decrypt_data(self, encrypted_data):
        """解密数据"""
        try:
            f = Fernet(self.encryption_key)
            decrypted_data = f.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except:
            return None
    
    def _get_hardware_info(self):
        """获取硬件信息"""
        try:
            hardware_info = {
                'system': platform.system(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'cpu': '',
                'motherboard': '',
                'disk_serial': '',
                'mac_address': '',
                'uuid': str(uuid.getnode())
            }
            
            if platform.system() == "Windows":
                # 获取CPU信息
                try:
                    result = subprocess.run(['wmic', 'cpu', 'get', 'ProcessorId', '/value'], 
                                          capture_output=True, text=True, timeout=10)
                    for line in result.stdout.split('\n'):
                        if 'ProcessorId=' in line:
                            hardware_info['cpu'] = line.split('=')[1].strip()
                            break
                except:
                    pass
                
                # 获取主板信息
                try:
                    result = subprocess.run(['wmic', 'baseboard', 'get', 'SerialNumber', '/value'], 
                                          capture_output=True, text=True, timeout=10)
                    for line in result.stdout.split('\n'):
                        if 'SerialNumber=' in line:
                            hardware_info['motherboard'] = line.split('=')[1].strip()
                            break
                except:
                    pass
                
                # 获取硬盘序列号
                try:
                    result = subprocess.run(['wmic', 'diskdrive', 'get', 'SerialNumber', '/value'], 
                                          capture_output=True, text=True, timeout=10)
                    for line in result.stdout.split('\n'):
                        if 'SerialNumber=' in line and line.split('=')[1].strip():
                            hardware_info['disk_serial'] = line.split('=')[1].strip()
                            break
                except:
                    pass
                
                # 获取MAC地址
                try:
                    result = subprocess.run(['getmac', '/fo', 'csv'], 
                                          capture_output=True, text=True, timeout=10)
                    lines = result.stdout.split('\n')
                    if len(lines) > 1:
                        mac = lines[1].split(',')[0].strip('"')
                        if mac and mac != 'N/A':
                            hardware_info['mac_address'] = mac
                except:
                    pass
            
            return hardware_info
            
        except Exception as e:
            print(f"获取硬件信息失败: {e}")
            return {
                'system': platform.system(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'uuid': str(uuid.getnode())
            }
    
    def _save_cache(self, data):
        """保存缓存"""
        try:
            encrypted_data = self._encrypt_data(data)
            if encrypted_data:
                with open(self.cache_file, 'wb') as f:
                    f.write(encrypted_data)
                return True
        except Exception as e:
            print(f"保存缓存失败: {e}")
        return False
    
    def _load_cache(self):
        """加载缓存"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'rb') as f:
                    encrypted_data = f.read()
                return self._decrypt_data(encrypted_data)
        except Exception as e:
            print(f"加载缓存失败: {e}")
        return None
    
    def verify_license_online(self, license_key):
        """在线验证卡密"""
        try:
            hardware_info = self._get_hardware_info()
            
            data = {
                'license_key': license_key,
                'hardware_info': hardware_info,
                'software_version': self.software_version
            }
            
            response = requests.post(
                f"{self.server_url}/api/v1/license/verify",
                json=data,
                timeout=10,
                headers={'User-Agent': f'MimiClient/{self.software_version}'}
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    # 保存验证成功的信息到缓存
                    cache_data = {
                        'license_key': license_key,
                        'hardware_info': hardware_info,
                        'expires_at': result.get('expires_at'),
                        'verified_at': datetime.utcnow().isoformat(),
                        'days_remaining': result.get('days_remaining'),
                        'success': True
                    }
                    self._save_cache(cache_data)
                    return True, result.get('message', '验证成功'), result.get('days_remaining', 0)
                else:
                    return False, result.get('error', '验证失败'), 0
            else:
                result = response.json()
                return False, result.get('error', '验证失败'), 0
                
        except requests.exceptions.RequestException as e:
            return None, f"网络连接失败: {str(e)}", 0
        except Exception as e:
            return None, f"验证过程中发生错误: {str(e)}", 0
    
    def verify_license_offline(self):
        """离线验证卡密"""
        try:
            cache_data = self._load_cache()
            if not cache_data or not cache_data.get('success'):
                return False, "无有效的离线验证信息", 0
            
            # 检查硬件指纹是否匹配
            current_hardware = self._get_hardware_info()
            cached_hardware = cache_data.get('hardware_info', {})
            
            # 关键硬件信息对比
            key_fields = ['cpu', 'motherboard', 'disk_serial', 'uuid']
            for field in key_fields:
                if cached_hardware.get(field) and current_hardware.get(field):
                    if cached_hardware[field] != current_hardware[field]:
                        return False, "硬件环境已改变，需要重新验证", 0
            
            # 检查是否过期
            expires_at_str = cache_data.get('expires_at')
            if expires_at_str:
                expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
                current_time = datetime.utcnow()
                
                if expires_at <= current_time:
                    return False, "卡密已过期", 0
                
                days_remaining = (expires_at - current_time).days
                return True, f"离线验证成功（剩余{days_remaining}天）", days_remaining
            
            return False, "缓存数据无效", 0
            
        except Exception as e:
            return False, f"离线验证失败: {str(e)}", 0
    
    def verify_license(self, license_key=None, allow_offline=True):
        """验证卡密（在线优先，离线备用）"""
        # 如果提供了新的卡密，优先在线验证
        if license_key:
            online_result = self.verify_license_online(license_key)
            if online_result[0] is not None:  # 在线验证有结果（成功或失败）
                return online_result
        
        # 如果允许离线验证，尝试使用缓存
        if allow_offline:
            offline_result = self.verify_license_offline()
            if offline_result[0]:  # 离线验证成功
                return offline_result
            else:
                # 离线验证失败，但可能是因为没有缓存，尝试在线验证缓存的卡密
                cache_data = self._load_cache()
                if cache_data and cache_data.get('license_key'):
                    online_result = self.verify_license_online(cache_data['license_key'])
                    if online_result[0] is not None:
                        return online_result
                
                return offline_result
        
        return False, "需要输入有效的卡密", 0
    
    def get_cached_license_info(self):
        """获取缓存的卡密信息"""
        try:
            cache_data = self._load_cache()
            if cache_data:
                return {
                    'license_key': cache_data.get('license_key', ''),
                    'expires_at': cache_data.get('expires_at', ''),
                    'days_remaining': cache_data.get('days_remaining', 0),
                    'verified_at': cache_data.get('verified_at', '')
                }
        except:
            pass
        return None
    
    def clear_cache(self):
        """清除缓存"""
        try:
            if self.cache_file.exists():
                self.cache_file.unlink()
            return True
        except:
            return False
    
    def check_update(self):
        """检查软件更新"""
        try:
            response = requests.get(
                f"{self.server_url}/api/v1/update/check",
                params={'version': self.software_version},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {'has_update': False, 'error': '检查更新失败'}
                
        except Exception as e:
            return {'has_update': False, 'error': f'检查更新失败: {str(e)}'}

# 测试函数
if __name__ == "__main__":
    # 创建许可证管理器实例
    license_manager = LicenseManager()
    
    print("[SEARCH] 硬件信息:")
    hardware_info = license_manager._get_hardware_info()
    for key, value in hardware_info.items():
        print(f"  {key}: {value}")
    
    print(f"\n📁 缓存文件路径: {license_manager.cache_file}")
    
    # 测试验证功能
    print("\n🧪 测试验证功能...")
    result = license_manager.verify_license()
    print(f"验证结果: {result}")
    
    # 检查缓存信息
    cache_info = license_manager.get_cached_license_info()
    if cache_info:
        print(f"\n📋 缓存信息: {cache_info}")
    
    # 检查更新
    print(f"\n[REFRESH] 检查更新...")
    update_info = license_manager.check_update()
    print(f"更新信息: {update_info}") 