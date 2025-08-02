#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 直连数据库卡密管理器
"""

import os
import sys
import json
import hashlib
import sqlite3
import platform
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
import uuid
import base64

class LicenseManager:
    """直连数据库卡密管理器"""
    
    def __init__(self):
        self.db_path = Path("deployment/server/videotrans_local.db")
        self.software_version = self._get_current_version()
        self.cache_file = self._get_cache_path()
        self.encryption_key = self._get_encryption_key()
        
        # 确保数据库目录存在
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 初始化数据库
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表结构"""
        try:
            if not self.db_path.exists():
                print("[INFO] 数据库文件不存在，正在创建...")
                conn = sqlite3.connect(str(self.db_path))
                cursor = conn.cursor()
                
                # 创建licenses表
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS licenses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        license_key TEXT UNIQUE NOT NULL,
                        key_type TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT 'unused',
                        created_at TEXT NOT NULL,
                        expires_at TEXT NOT NULL,
                        used_at TEXT,
                        used_by TEXT,
                        last_check TEXT
                    )
                """)
                
                # 创建usage_stats表
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usage_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        license_key TEXT NOT NULL,
                        check_time TEXT NOT NULL,
                        status TEXT NOT NULL,
                        ip_address TEXT,
                        user_agent TEXT
                    )
                """)
                
                conn.commit()
                conn.close()
                print("[OK] 数据库初始化完成")
        except Exception as e:
            print(f"[ERROR] 数据库初始化失败: {e}")
    
    def _get_current_version(self):
        """动态获取当前软件版本"""
        try:
            # 尝试从version.json文件读取版本号
            version_file = Path(__file__).parent.parent.parent / 'version.json'
            if version_file.exists():
                with open(version_file, 'r', encoding='utf-8') as f:
                    version_data = json.load(f)
                    return version_data.get('version', '1.0')
        except Exception as e:
            print(f"读取版本文件失败: {e}")
        
        # 如果无法读取版本文件，返回默认版本
        return "1.0"
    
    def _get_cache_path(self):
        """获取缓存文件路径"""
        if platform.system() == "Windows":
            cache_dir = Path(os.environ.get('APPDATA', '')) / 'VideoTransLicense'
        else:
            cache_dir = Path.home() / '.videotrans_license'
        
        cache_dir.mkdir(exist_ok=True)
        return cache_dir / 'license_cache.dat'
    
    def _get_encryption_key(self):
        """获取加密密钥"""
        # 基于硬件信息生成固定密钥
        hardware_info = self._get_hardware_info()
        key_string = f"VIDEOTRANS_{hardware_info.get('cpu', '')}_{hardware_info.get('motherboard', '')}"
        key_hash = hashlib.sha256(key_string.encode()).digest()
        return base64.urlsafe_b64encode(key_hash)
    
    def _encrypt_data(self, data):
        """加密数据"""
        try:
            from cryptography.fernet import Fernet
            f = Fernet(self.encryption_key)
            json_data = json.dumps(data)
            return f.encrypt(json_data.encode())
        except:
            # 如果加密失败，使用简单编码
            return base64.b64encode(json.dumps(data).encode())
    
    def _decrypt_data(self, encrypted_data):
        """解密数据"""
        try:
            from cryptography.fernet import Fernet
            f = Fernet(self.encryption_key)
            decrypted_data = f.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except:
            # 尝试简单解码
            try:
                return json.loads(base64.b64decode(encrypted_data).decode())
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
            }
            
            # Windows系统获取CPU和主板信息
            if platform.system() == "Windows":
                try:
                    # 获取CPU信息
                    cpu_info = subprocess.check_output(
                        ['wmic', 'cpu', 'get', 'name'], 
                        text=True, 
                        stderr=subprocess.DEVNULL
                    ).strip().split('\n')[1]
                    hardware_info['cpu'] = cpu_info[:20]  # 取前20个字符
                except:
                    hardware_info['cpu'] = platform.processor()[:20]
                
                try:
                    # 获取主板信息
                    board_info = subprocess.check_output(
                        ['wmic', 'baseboard', 'get', 'product'], 
                        text=True, 
                        stderr=subprocess.DEVNULL
                    ).strip().split('\n')[1]
                    hardware_info['motherboard'] = board_info[:20]  # 取前20个字符
                except:
                    hardware_info['motherboard'] = platform.machine()[:20]
            
            return hardware_info
        except Exception as e:
            print(f"获取硬件信息失败: {e}")
            return {
                'system': platform.system(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'cpu': 'unknown',
                'motherboard': 'unknown'
            }
    
    def _save_cache(self, data):
        """保存缓存数据"""
        try:
            encrypted_data = self._encrypt_data(data)
            with open(self.cache_file, 'wb') as f:
                f.write(encrypted_data)
            return True
        except Exception as e:
            print(f"保存缓存失败: {e}")
            return False
    
    def _load_cache(self):
        """加载缓存数据"""
        try:
            if not self.cache_file.exists():
                return None
            
            with open(self.cache_file, 'rb') as f:
                encrypted_data = f.read()
            
            return self._decrypt_data(encrypted_data)
        except Exception as e:
            print(f"加载缓存失败: {e}")
            return None
    
    def verify_license_direct(self, license_key):
        """直连数据库验证卡密"""
        if not self.db_path.exists():
            return False, "数据库文件不存在", 0
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 查询卡密
            cursor.execute("""
                SELECT key_type, status, expires_at, used_at, used_by
                FROM licenses
                WHERE license_key = ?
            """, (license_key,))
            
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, "卡密不存在", 0
            
            key_type, status, expires_at, used_at, used_by = result
            
            # 检查是否过期
            expires_date = datetime.fromisoformat(expires_at)
            is_expired = expires_date < datetime.utcnow()
            
            if is_expired:
                # 更新状态为过期
                cursor.execute("""
                    UPDATE licenses SET status = 'expired'
                    WHERE license_key = ?
                """, (license_key,))
                conn.commit()
                status = 'expired'
            
            # 记录使用统计
            cursor.execute("""
                INSERT INTO usage_stats (license_key, check_time, status, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?)
            """, (
                license_key,
                datetime.utcnow().isoformat(),
                status,
                "127.0.0.1",  # 本地检查
                f"VideoTrans-{self.software_version}"
            ))
            
            # 如果是首次使用，更新使用信息
            if status == 'unused':
                cursor.execute("""
                    UPDATE licenses SET status = 'used', used_at = ?, used_by = ?
                    WHERE license_key = ?
                """, (
                    datetime.utcnow().isoformat(),
                    f"VideoTrans-{self.software_version}",
                    license_key
                ))
                conn.commit()
                status = 'used'
            
            conn.close()
            
            # 返回结果
            if status == 'unused' or status == 'used':
                return True, "卡密有效", 999
            elif status == 'expired':
                return False, "卡密已过期", 0
            else:
                return False, f"卡密状态异常: {status}", 0
                
        except Exception as e:
            print(f"[ERROR] 验证卡密失败: {e}")
            return False, f"验证失败: {str(e)}", 0
    
    def verify_license_offline(self):
        """离线验证（使用缓存）"""
        cached_data = self._load_cache()
        if cached_data:
            # 检查缓存是否过期
            cached_time = datetime.fromisoformat(cached_data.get('cached_at', '2000-01-01'))
            if datetime.utcnow() - cached_time < timedelta(hours=24):  # 24小时缓存
                return True, "离线验证通过", cached_data.get('remaining_days', 999)
        
        return False, "离线验证失败", 0
    
    def verify_license(self, license_key=None, allow_offline=True):
        """验证卡密"""
        # 首先尝试离线验证
        if allow_offline:
            success, message, remaining_days = self.verify_license_offline()
            if success:
                return success, message, remaining_days
        
        # 如果没有提供卡密，尝试从缓存获取
        if not license_key:
            cached_data = self._load_cache()
            if cached_data:
                license_key = cached_data.get('license_key')
        
        if not license_key:
            return False, "未提供卡密", 0
        
        # 直连数据库验证
        success, message, remaining_days = self.verify_license_direct(license_key)
        
        if success:
            # 保存到缓存
            cache_data = {
                'license_key': license_key,
                'cached_at': datetime.utcnow().isoformat(),
                'remaining_days': remaining_days,
                'status': 'valid'
            }
            self._save_cache(cache_data)
        
        return success, message, remaining_days
    
    def get_cached_license_info(self):
        """获取缓存的卡密信息"""
        return self._load_cache()
    
    def clear_cache(self):
        """清除缓存"""
        try:
            if self.cache_file.exists():
                self.cache_file.unlink()
            return True
        except Exception as e:
            print(f"清除缓存失败: {e}")
            return False
    
    def check_update(self):
        """检查更新（简化版本）"""
        return {
            'has_update': False,
            'latest_version': self.software_version,
            'current_version': self.software_version,
            'update_description': '当前已是最新版本',
            'is_force_update': False,
            'error': None
        }