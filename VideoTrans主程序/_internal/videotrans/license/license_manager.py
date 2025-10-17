#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 直连数据库卡密管理器
"""

import os
import sys
import json
import hashlib
import platform
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Tuple
import uuid
import pymysql
from pymysql.cursors import DictCursor
import base64

class LicenseManager:
    """直连数据库卡密管理器"""
    
    def __init__(self):
        # MySQL数据库配置 - 使用外网地址
        self.db_config = {
            'host': 'rm-f8z3k8k041qa2u3mcio.mysql.rds.aliyuncs.com',  # 外网地址
            'port': 3306,
            'user': 'root',
            'password': 'm18003918041-',
            'database': 'mimi',
            'charset': 'utf8mb4',
            'cursorclass': DictCursor
        }
        
        self.software_version = self._get_current_version()
        self.cache_file = self._get_cache_path()
        self.encryption_key = self._get_encryption_key()
        
        # 测试数据库连接
        self._test_connection()
    
    def _test_connection(self):
        """测试数据库连接"""
        try:
            conn = pymysql.connect(**self.db_config)
            conn.close()
            print("[OK] 云端MySQL数据库连接成功")
        except Exception as e:
            print(f"[ERROR] 云端MySQL数据库连接失败: {e}")
            raise
    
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
        """获取缓存文件路径（相对程序目录，不使用 C 盘或 APPDATA）"""
        try:
            # 优先使用程序根目录（与运行目录相对），兼容打包与源码运行
            if getattr(sys, 'frozen', False):
                base_dir = Path(sys.executable).parent
                internal_dir = base_dir / '_internal'
                base_dir = internal_dir if internal_dir.exists() else base_dir
            else:
                # 项目结构: videotrans/license/license_manager.py → 根目录上溯三级
                base_dir = Path(__file__).resolve().parents[3]

            cache_dir = base_dir / 'mimi_custom' / 'license'
            cache_dir.mkdir(parents=True, exist_ok=True)
            return cache_dir / 'license_cache.dat'
        except Exception:
            # 回退到当前工作目录
            fallback = Path.cwd() / 'mimi_custom' / 'license'
            fallback.mkdir(parents=True, exist_ok=True)
            return fallback / 'license_cache.dat'
    
    def _get_encryption_key(self):
        """获取加密密钥"""
        # 基于硬件信息生成固定密钥
        hardware_info = self._get_hardware_info()
        key_string = f"VIDEOTRANS_{hardware_info.get('cpu', '')}_{hardware_info.get('motherboard', '')}"
        key_hash = hashlib.sha256(key_string.encode()).digest()
        return base64.urlsafe_b64encode(key_hash)
    
    def _get_hardware_id(self):
        """获取硬件ID"""
        hardware_info = self._get_hardware_info()
        hardware_string = json.dumps(hardware_info, sort_keys=True)
        return hashlib.md5(hardware_string.encode()).hexdigest()
    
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
    
    def verify_license_direct(self, license_key, force_online=False):
        """直接验证卡密（云端数据库）"""
        try:
            conn = pymysql.connect(**self.db_config)
            cursor = conn.cursor()
            
            # 查询卡密
            cursor.execute("""
                SELECT license_key, key_type, status, activated_at, expires_at, hardware_id
                FROM licenses
                WHERE license_key = %s
            """, (license_key,))
            
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, "卡密不存在", 0
            
            license_data = result
            
            # 检查是否过期
            if license_data['expires_at']:
                is_expired = license_data['expires_at'] < datetime.utcnow()
                
                if is_expired:
                    # 更新状态为过期
                    cursor.execute("""
                        UPDATE licenses SET status = 'expired'
                        WHERE license_key = %s
                    """, (license_key,))
                    conn.commit()
                    license_data['status'] = 'expired'
                    conn.close()
                    return False, "卡密已过期", 0
            
            # 检查设备绑定（一机一码逻辑）
            current_hardware_id = self._get_hardware_id()
            stored_hardware_id = license_data.get('hardware_id')
            
            # 只有在卡密已经激活且状态为active时才检查设备绑定
            if license_data['status'] == 'active' and stored_hardware_id and stored_hardware_id != current_hardware_id:
                conn.close()
                return False, f"卡密已被其他设备绑定，当前设备ID: {current_hardware_id[:8]}...", 0
            
            # 如果是unused状态，允许绑定到当前设备
            if license_data['status'] == 'unused' and not stored_hardware_id:
                # 更新硬件ID（但不激活）
                cursor.execute("""
                    UPDATE licenses SET 
                    hardware_id = %s,
                    last_check = %s
                    WHERE license_key = %s
                """, (
                    current_hardware_id,
                    datetime.utcnow(),
                    license_key
                ))
                conn.commit()
                license_data['hardware_id'] = current_hardware_id
            
            # 记录使用统计（如果表存在）
            try:
                cursor.execute("""
                    INSERT INTO operation_logs (operation_type, license_key, operation_data, created_at)
                    VALUES (%s, %s, %s, %s)
                """, (
                    'license_check',
                    license_key,
                    json.dumps({'status': license_data['status'], 'software_version': self.software_version}),
                    datetime.utcnow()
                ))
            except Exception as e:
                print(f"[WARN] 记录操作日志失败: {e}")
                # 继续执行，不影响验证流程
            

            
            conn.close()
            
            # 计算剩余天数
            remaining_days = 0
            if license_data['status'] == 'unused' or license_data['status'] == 'active':
                if license_data['expires_at']:
                    current_date = datetime.utcnow()
                    if license_data['expires_at'] > current_date:
                        remaining_days = (license_data['expires_at'] - current_date).days
                    else:
                        remaining_days = 0
                        license_data['status'] = 'expired'
            
            # 返回结果
            if license_data['status'] == 'unused' or license_data['status'] == 'active':
                return True, "卡密有效", remaining_days
            elif license_data['status'] == 'expired':
                return False, "卡密已过期", 0
            else:
                return False, f"卡密状态异常: {license_data['status']}", 0
                
        except Exception as e:
            print(f"[ERROR] 验证卡密失败: {e}")
            return False, f"验证失败: {str(e)}", 0
    
    def activate_license(self, license_key: str) -> Tuple[bool, str]:
        """激活卡密（只有用户点击开始使用后才调用）"""
        try:
            conn = pymysql.connect(**self.db_config)
            cursor = conn.cursor()
            
            # 查询卡密信息
            cursor.execute("""
                SELECT status, hardware_id FROM licenses 
                WHERE license_key = %s
            """, (license_key,))
            
            result = cursor.fetchone()
            if not result:
                conn.close()
                return False, "卡密不存在"
            
            license_data = dict(result)
            
            # 检查设备绑定（只有在卡密已经激活的情况下才检查）
            current_hardware_id = self._get_hardware_id()
            stored_hardware_id = license_data.get('hardware_id')
            
            if license_data['status'] == 'active' and stored_hardware_id and stored_hardware_id != current_hardware_id:
                conn.close()
                return False, "卡密已被其他设备绑定"
            
            # 如果卡密已经是激活状态，直接返回成功
            if license_data['status'] == 'active':
                # 更新最后检查时间
                cursor.execute("""
                    UPDATE licenses SET last_check = %s
                    WHERE license_key = %s
                """, (datetime.utcnow(), license_key))
                conn.commit()
                conn.close()
                
                # 保存到缓存
                cache_data = {
                    'license_key': license_key,
                    'activated_at': datetime.utcnow().isoformat(),
                    'hardware_id': current_hardware_id,
                    'status': 'active'
                }
                self._save_cache(cache_data)
                
                return True, "卡密已激活，无需重复激活"
            
            # 激活卡密（只有unused状态的卡密才需要激活）
            cursor.execute("""
                UPDATE licenses SET 
                status = 'active', 
                activated_at = %s,
                last_check = %s
                WHERE license_key = %s
            """, (
                datetime.utcnow(),
                datetime.utcnow(),
                license_key
            ))
            
            conn.commit()
            conn.close()
            
            # 保存到缓存
            cache_data = {
                'license_key': license_key,
                'activated_at': datetime.utcnow().isoformat(),
                'hardware_id': current_hardware_id,
                'status': 'active'
            }
            self._save_cache(cache_data)
            
            return True, "卡密激活成功"
            
        except Exception as e:
            return False, f"激活失败: {e}"
    
    def verify_license_offline(self):
        """离线验证（使用缓存）"""
        cached_data = self._load_cache()
        if cached_data:
            # 检查缓存是否过期
            cached_time = datetime.fromisoformat(cached_data.get('cached_at', '2000-01-01'))
            if datetime.utcnow() - cached_time < timedelta(hours=24):  # 24小时缓存
                remaining_days = cached_data.get('remaining_days', 0)
                return True, "离线验证通过", remaining_days
            
            # 如果没有cached_at，但有activated_at，也认为是有效的
            if 'activated_at' in cached_data:
                return True, "离线验证通过", cached_data.get('remaining_days', 0)
        
        return False, "离线验证失败", 0
    
    def verify_license(self, license_key=None, allow_offline=True, force_online=False):
        """验证卡密"""
        # 如果没有提供卡密，尝试从缓存获取
        if not license_key:
            cached_data = self._load_cache()
            if cached_data:
                license_key = cached_data.get('license_key')
        
        if not license_key:
            return False, "未提供卡密", 0
        
        # 如果强制在线验证或不允许离线验证，直接进行云端验证
        if force_online or not allow_offline:
            success, message, remaining_days = self.verify_license_direct(license_key, force_online=True)
            return success, message, remaining_days
        
        # 首先尝试离线验证（仅用于程序启动时的缓存检查）
        if allow_offline:
            success, message, remaining_days = self.verify_license_offline()
            if success:
                # 检查缓存中的卡密是否过期
                cached_data = self._load_cache()
                if cached_data:
                    cached_time = datetime.fromisoformat(cached_data.get('cached_at', '2000-01-01'))
                    if datetime.utcnow() - cached_time < timedelta(hours=24):  # 24小时缓存
                        return success, message, remaining_days
                    else:
                        # 缓存过期，清除缓存
                        self.clear_cache()
                        return False, "缓存已过期，需要重新验证", 0
        
        # 直连数据库验证
        success, message, remaining_days = self.verify_license_direct(license_key, force_online=True)
        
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