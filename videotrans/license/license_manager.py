#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 云端卡密管理器（优化版）
- 所有新用户验证必须通过云端数据库
- 老用户本地缓存可用于快速启动
- 严格的一机一码绑定
- 精确的过期时间校验
"""

import os
import sys
import json
import hashlib
import platform
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Tuple, Optional, Dict
import uuid
import base64

try:
    import pymysql
    from pymysql.cursors import DictCursor
    PYMYSQL_AVAILABLE = True
except ImportError:
    PYMYSQL_AVAILABLE = False
    DictCursor = None  # 设置为 None，避免 NameError
    print("[WARN] pymysql 未安装，卡密验证功能不可用")


class LicenseManager:
    """云端卡密管理器（优化版）"""
    
    def __init__(self):
        # MySQL数据库配置 - 使用外网地址
        self.db_config = {
            'host': 'rm-f8z3k8k041qa2u3mcio.mysql.rds.aliyuncs.com',
            'port': 3306,
            'user': 'root',
            'password': 'm18003918041-',
            'database': 'mimi',
            'charset': 'utf8mb4',
            'cursorclass': DictCursor if PYMYSQL_AVAILABLE else None,
            'connect_timeout': 10,
            'read_timeout': 30,
            'write_timeout': 30
        }
        
        self.software_version = self._get_current_version()
        self.cache_file = self._get_cache_path()
        self.encryption_key = self._get_encryption_key()
        self.hardware_id = self._get_hardware_id()
        
        # 连接状态
        self._connection_tested = False
        self._connection_ok = False
    
    def _get_current_version(self) -> str:
        """动态获取当前软件版本"""
        try:
            version_file = Path(__file__).parent.parent.parent / 'version.json'
            if version_file.exists():
                with open(version_file, 'r', encoding='utf-8') as f:
                    version_data = json.load(f)
                    return version_data.get('version', '1.0')
        except Exception as e:
            print(f"[WARN] 读取版本文件失败: {e}")
        return "1.0"
    
    def _get_cache_path(self) -> Path:
        """获取缓存文件路径"""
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
    
    def _get_encryption_key(self) -> bytes:
        """获取加密密钥"""
        hardware_info = self._get_hardware_info()
        key_string = f"VIDEOTRANS_{hardware_info.get('cpu', '')}_{hardware_info.get('motherboard', '')}"
        key_hash = hashlib.sha256(key_string.encode()).digest()
        return base64.urlsafe_b64encode(key_hash)
    
    def _get_hardware_id(self) -> str:
        """获取硬件ID（用于一机一码绑定）"""
        hardware_info = self._get_hardware_info()
        hardware_string = json.dumps(hardware_info, sort_keys=True)
        return hashlib.md5(hardware_string.encode()).hexdigest()
    
    def _get_hardware_info(self) -> Dict:
        """获取硬件信息"""
        try:
            hardware_info = {
                'system': platform.system(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'cpu': '',
                'motherboard': '',
            }
            
            if platform.system() == "Windows":
                try:
                    cpu_info = subprocess.check_output(
                        ['wmic', 'cpu', 'get', 'name'], 
                        text=True, 
                        stderr=subprocess.DEVNULL,
                        creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
                    ).strip().split('\n')[1]
                    hardware_info['cpu'] = cpu_info[:20]
                except:
                    hardware_info['cpu'] = platform.processor()[:20]
                
                try:
                    board_info = subprocess.check_output(
                        ['wmic', 'baseboard', 'get', 'product'], 
                        text=True, 
                        stderr=subprocess.DEVNULL,
                        creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
                    ).strip().split('\n')[1]
                    hardware_info['motherboard'] = board_info[:20]
                except:
                    hardware_info['motherboard'] = platform.machine()[:20]
            
            return hardware_info
        except Exception as e:
            print(f"[WARN] 获取硬件信息失败: {e}")
            return {
                'system': platform.system(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'cpu': 'unknown',
                'motherboard': 'unknown'
            }
    
    def _encrypt_data(self, data: Dict) -> bytes:
        """加密数据"""
        try:
            from cryptography.fernet import Fernet
            f = Fernet(self.encryption_key)
            json_data = json.dumps(data)
            return f.encrypt(json_data.encode())
        except:
            return base64.b64encode(json.dumps(data).encode())
    
    def _decrypt_data(self, encrypted_data: bytes) -> Optional[Dict]:
        """解密数据"""
        try:
            from cryptography.fernet import Fernet
            f = Fernet(self.encryption_key)
            decrypted_data = f.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except:
            try:
                return json.loads(base64.b64decode(encrypted_data).decode())
            except:
                return None
    
    def _save_cache(self, data: Dict) -> bool:
        """保存缓存数据"""
        try:
            encrypted_data = self._encrypt_data(data)
            with open(self.cache_file, 'wb') as f:
                f.write(encrypted_data)
            return True
        except Exception as e:
            print(f"[WARN] 保存缓存失败: {e}")
            return False
    
    def _load_cache(self) -> Optional[Dict]:
        """加载缓存数据"""
        try:
            if not self.cache_file.exists():
                return None
            with open(self.cache_file, 'rb') as f:
                encrypted_data = f.read()
            return self._decrypt_data(encrypted_data)
        except Exception as e:
            print(f"[WARN] 加载缓存失败: {e}")
            return None
    
    def clear_cache(self) -> bool:
        """清除缓存"""
        try:
            if self.cache_file.exists():
                self.cache_file.unlink()
            return True
        except Exception as e:
            print(f"[WARN] 清除缓存失败: {e}")
            return False
    
    def get_cached_license_info(self) -> Optional[Dict]:
        """获取缓存的卡密信息"""
        return self._load_cache()
    
    def test_connection(self) -> Tuple[bool, str]:
        """测试数据库连接"""
        if not PYMYSQL_AVAILABLE:
            return False, "pymysql 未安装"
        
        try:
            conn = pymysql.connect(**self.db_config)
            conn.close()
            self._connection_tested = True
            self._connection_ok = True
            return True, "连接成功"
        except Exception as e:
            self._connection_tested = True
            self._connection_ok = False
            return False, f"连接失败: {str(e)}"

    
    def verify_license_cloud(self, license_key: str) -> Tuple[bool, str, int]:
        """
        云端验证卡密（核心方法）
        - 必须通过云端数据库验证
        - 严格的一机一码绑定
        - 精确的过期时间校验
        
        返回: (成功/失败, 消息, 剩余天数)
        """
        if not PYMYSQL_AVAILABLE:
            return False, "数据库模块未安装，无法验证", 0
        
        if not license_key or not license_key.strip():
            return False, "卡密不能为空", 0
        
        license_key = license_key.strip()
        
        try:
            conn = pymysql.connect(**self.db_config)
            cursor = conn.cursor()
            
            # 查询卡密
            cursor.execute("""
                SELECT license_key, key_type, status, activated_at, expires_at, hardware_id, created_at
                FROM licenses
                WHERE license_key = %s
            """, (license_key,))
            
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, "卡密不存在，请检查输入是否正确", 0
            
            license_data = result
            current_time = datetime.utcnow()
            
            # 1. 检查卡密状态
            status = license_data.get('status', '')
            
            if status == 'banned':
                conn.close()
                return False, "此卡密已被禁用，请联系客服", 0
            
            if status == 'expired':
                conn.close()
                return False, "此卡密已过期，请续费或购买新卡密", 0
            
            # 2. 检查过期时间（精确校验）
            expires_at = license_data.get('expires_at')
            if expires_at and expires_at < current_time:
                # 更新数据库状态为过期
                cursor.execute("""
                    UPDATE licenses SET status = 'expired', last_check = %s
                    WHERE license_key = %s
                """, (current_time, license_key))
                conn.commit()
                conn.close()
                return False, "此卡密已过期，请续费或购买新卡密", 0
            
            # 3. 严格的一机一码绑定检查
            stored_hardware_id = license_data.get('hardware_id')
            
            if status == 'active' and stored_hardware_id:
                # 卡密已激活，检查设备绑定
                if stored_hardware_id != self.hardware_id:
                    conn.close()
                    return False, f"此卡密已绑定到其他设备，无法在当前设备使用\n如需解绑请联系客服", 0
            
            # 4. 首次激活处理
            if status == 'unused':
                # 计算过期时间
                key_type = license_data.get('key_type', '30d')
                days_map = {'7d': 7, '30d': 30, '90d': 90, '365d': 365}
                days = days_map.get(key_type, 30)
                new_expires_at = current_time + timedelta(days=days)
                
                # 激活卡密并绑定设备
                cursor.execute("""
                    UPDATE licenses SET 
                        status = 'active',
                        hardware_id = %s,
                        activated_at = %s,
                        expires_at = %s,
                        last_check = %s
                    WHERE license_key = %s
                """, (self.hardware_id, current_time, new_expires_at, current_time, license_key))
                conn.commit()
                
                expires_at = new_expires_at
                print(f"[OK] 卡密首次激活成功，绑定设备: {self.hardware_id[:8]}...")
            else:
                # 已激活的卡密，更新最后检查时间
                cursor.execute("""
                    UPDATE licenses SET last_check = %s
                    WHERE license_key = %s
                """, (current_time, license_key))
                conn.commit()
            
            # 5. 记录操作日志
            try:
                cursor.execute("""
                    INSERT INTO operation_logs (operation_type, license_key, operation_data, created_at)
                    VALUES (%s, %s, %s, %s)
                """, (
                    'license_verify',
                    license_key,
                    json.dumps({
                        'hardware_id': self.hardware_id,
                        'software_version': self.software_version,
                        'status': 'success'
                    }),
                    current_time
                ))
                conn.commit()
            except Exception as e:
                print(f"[WARN] 记录操作日志失败: {e}")
            
            conn.close()
            
            # 6. 计算剩余天数
            remaining_days = 0
            if expires_at:
                remaining_days = max(0, (expires_at - current_time).days)
            
            # 7. 保存到本地缓存（用于老用户快速启动）
            cache_data = {
                'license_key': license_key,
                'hardware_id': self.hardware_id,
                'expires_at': expires_at.isoformat() if expires_at else None,
                'remaining_days': remaining_days,
                'cached_at': current_time.isoformat(),
                'status': 'valid'
            }
            self._save_cache(cache_data)
            
            return True, "验证成功", remaining_days
            
        except pymysql.err.OperationalError as e:
            error_msg = str(e)
            if 'connect' in error_msg.lower() or 'timeout' in error_msg.lower():
                return False, "无法连接到验证服务器，请检查网络连接", 0
            return False, f"数据库操作失败: {error_msg}", 0
        except Exception as e:
            print(f"[ERROR] 云端验证失败: {e}")
            return False, f"验证过程中发生错误: {str(e)}", 0
    
    def verify_license_cached(self) -> Tuple[bool, str, int]:
        """
        使用本地缓存验证（仅用于老用户快速启动）
        - 检查缓存是否存在且有效
        - 检查缓存的设备ID是否匹配
        - 检查缓存的过期时间
        
        返回: (成功/失败, 消息, 剩余天数)
        """
        cached_data = self._load_cache()
        
        if not cached_data:
            return False, "未找到本地缓存，请输入卡密进行验证", 0
        
        # 检查缓存的设备ID
        cached_hardware_id = cached_data.get('hardware_id')
        if cached_hardware_id and cached_hardware_id != self.hardware_id:
            self.clear_cache()
            return False, "设备信息不匹配，请重新验证", 0
        
        # 检查缓存的过期时间
        expires_at_str = cached_data.get('expires_at')
        if expires_at_str:
            try:
                expires_at = datetime.fromisoformat(expires_at_str)
                current_time = datetime.utcnow()
                
                if expires_at < current_time:
                    self.clear_cache()
                    return False, "卡密已过期，请续费或购买新卡密", 0
                
                remaining_days = max(0, (expires_at - current_time).days)
                
                # 检查缓存时间（超过24小时需要重新云端验证）
                cached_at_str = cached_data.get('cached_at')
                if cached_at_str:
                    cached_at = datetime.fromisoformat(cached_at_str)
                    if current_time - cached_at > timedelta(hours=24):
                        # 缓存超过24小时，需要云端验证
                        license_key = cached_data.get('license_key')
                        if license_key:
                            return self.verify_license_cloud(license_key)
                        return False, "缓存已过期，请重新验证", 0
                
                return True, "本地验证通过", remaining_days
                
            except Exception as e:
                print(f"[WARN] 解析缓存过期时间失败: {e}")
                return False, "缓存数据损坏，请重新验证", 0
        
        return False, "缓存数据不完整，请重新验证", 0
    
    def verify_license(self, license_key: str = None, allow_offline: bool = True, force_online: bool = False) -> Tuple[bool, str, int]:
        """
        统一的卡密验证入口
        
        参数:
            license_key: 卡密（如果为空，尝试从缓存获取）
            allow_offline: 是否允许离线验证（使用缓存）
            force_online: 是否强制在线验证
        
        返回: (成功/失败, 消息, 剩余天数)
        """
        # 如果提供了卡密，必须进行云端验证
        if license_key and license_key.strip():
            return self.verify_license_cloud(license_key.strip())
        
        # 如果强制在线验证
        if force_online:
            cached_data = self._load_cache()
            if cached_data and cached_data.get('license_key'):
                return self.verify_license_cloud(cached_data['license_key'])
            return False, "未找到卡密，请输入卡密进行验证", 0
        
        # 尝试使用缓存验证（老用户快速启动）
        if allow_offline:
            success, message, days = self.verify_license_cached()
            if success:
                return success, message, days
            
            # 缓存验证失败，尝试云端验证
            cached_data = self._load_cache()
            if cached_data and cached_data.get('license_key'):
                return self.verify_license_cloud(cached_data['license_key'])
        
        return False, "请输入卡密进行验证", 0
    
    def activate_license(self, license_key: str) -> Tuple[bool, str]:
        """
        激活卡密（兼容旧接口）
        实际上 verify_license_cloud 已经包含了激活逻辑
        """
        success, message, _ = self.verify_license_cloud(license_key)
        return success, message
    
    def check_update(self) -> Dict:
        """检查更新（简化版本）"""
        return {
            'has_update': False,
            'latest_version': self.software_version,
            'current_version': self.software_version,
            'update_description': '当前已是最新版本',
            'is_force_update': False,
            'error': None
        }
