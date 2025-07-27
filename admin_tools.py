#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 管理工具
用于查看和维护卡密系统
"""

import requests
import json
import sys
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from tabulate import tabulate

class VideoTransAdmin:
    def __init__(self):
        self.server_url = "http://localhost:5000"
        self.admin_token = "42068654891"
        self.db_path = Path("deployment/server/videotrans_local.db")
    
    def test_connection(self):
        """测试服务器连接"""
        try:
            response = requests.get(f"{self.server_url}/", timeout=5)
            if response.status_code == 200:
                print("✅ 服务器连接正常")
                return True
            else:
                print(f"⚠️ 服务器响应异常: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 服务器连接失败: {e}")
            return False
    
    def get_system_stats(self):
        """获取系统统计"""
        try:
            response = requests.get(f"{self.server_url}/api/v1/stats",
                                  headers={'Authorization': self.admin_token})
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ 获取统计失败: {response.text}")
                return None
        except Exception as e:
            print(f"❌ 统计请求异常: {e}")
            return None
    
    def generate_licenses(self, key_type='30d', quantity=1):
        """生成卡密"""
        try:
            response = requests.post(f"{self.server_url}/api/v1/license/generate",
                headers={'Authorization': self.admin_token, 'Content-Type': 'application/json'},
                json={'key_type': key_type, 'quantity': quantity})
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功生成 {quantity} 个 {key_type} 卡密:")
                for license_key in result.get('licenses', []):
                    print(f"  📋 {license_key}")
                return result.get('licenses', [])
            else:
                print(f"❌ 生成失败: {response.text}")
                return []
        except Exception as e:
            print(f"❌ 生成请求失败: {e}")
            return []
    
    def view_database_direct(self):
        """直接查看数据库内容"""
        if not self.db_path.exists():
            print(f"❌ 数据库文件不存在: {self.db_path}")
            return
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 查看卡密表
            print("\n📋 卡密信息:")
            cursor.execute("""
                SELECT license_key, key_type, status, 
                       activated_at, expires_at, created_at 
                FROM licenses 
                ORDER BY created_at DESC LIMIT 20
            """)
            
            licenses = cursor.fetchall()
            if licenses:
                headers = ['卡密', '类型', '状态', '激活时间', '过期时间', '创建时间']
                table_data = []
                for license_data in licenses:
                    license_key = license_data[0]
                    # 对卡密进行脱敏处理
                    masked_key = license_key[:8] + '****' + license_key[-4:] if len(license_key) > 12 else license_key
                    
                    row = [
                        masked_key,
                        license_data[1],
                        license_data[2],
                        license_data[3][:19] if license_data[3] else '-',
                        license_data[4][:19] if license_data[4] else '-',
                        license_data[5][:19] if license_data[5] else '-'
                    ]
                    table_data.append(row)
                
                print(tabulate(table_data, headers=headers, tablefmt='grid'))
            else:
                print("  📝 暂无卡密记录")
            
            # 查看用户表
            print("\n👥 用户信息:")
            cursor.execute("""
                SELECT hardware_id, license_key, software_version, 
                       last_login, login_count, created_at 
                FROM users 
                ORDER BY last_login DESC LIMIT 10
            """)
            
            users = cursor.fetchall()
            if users:
                headers = ['硬件指纹', '卡密', '软件版本', '最后登录', '登录次数', '创建时间']
                table_data = []
                for user_data in users:
                    # 硬件指纹脱敏
                    hardware_id = user_data[0]
                    masked_hardware = hardware_id[:8] + '****' + hardware_id[-4:] if len(hardware_id) > 12 else hardware_id
                    
                    # 卡密脱敏
                    license_key = user_data[1]
                    masked_license = license_key[:8] + '****' + license_key[-4:] if len(license_key) > 12 else license_key
                    
                    row = [
                        masked_hardware,
                        masked_license,
                        user_data[2],
                        user_data[3][:19] if user_data[3] else '-',
                        user_data[4],
                        user_data[5][:19] if user_data[5] else '-'
                    ]
                    table_data.append(row)
                
                print(tabulate(table_data, headers=headers, tablefmt='grid'))
            else:
                print("  📝 暂无用户记录")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ 数据库查询失败: {e}")
    
    def check_license_status(self, license_key):
        """检查特定卡密状态"""
        if not self.db_path.exists():
            print(f"❌ 数据库文件不存在")
            return
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT license_key, key_type, status, hardware_id,
                       activated_at, expires_at, created_at, last_check
                FROM licenses 
                WHERE license_key = ?
            """, (license_key,))
            
            license_data = cursor.fetchone()
            if license_data:
                print(f"\n🔍 卡密详情: {license_key}")
                print(f"  类型: {license_data[1]}")
                print(f"  状态: {license_data[2]}")
                print(f"  硬件绑定: {license_data[3][:16] + '****' if license_data[3] else '未绑定'}")
                print(f"  激活时间: {license_data[4] or '未激活'}")
                print(f"  过期时间: {license_data[5] or '未设置'}")
                print(f"  创建时间: {license_data[6]}")
                print(f"  最后检查: {license_data[7] or '从未检查'}")
                
                # 计算剩余天数
                if license_data[5]:  # 如果有过期时间
                    expires_at = datetime.fromisoformat(license_data[5].replace('Z', '').replace('+00:00', ''))
                    current_time = datetime.utcnow()
                    days_remaining = (expires_at - current_time).days
                    print(f"  剩余天数: {days_remaining} 天")
                
                # 查看使用此卡密的用户
                cursor.execute("""
                    SELECT hardware_id, software_version, last_login, login_count
                    FROM users 
                    WHERE license_key = ?
                """, (license_key,))
                
                user_data = cursor.fetchone()
                if user_data:
                    print(f"\n👤 用户信息:")
                    print(f"  硬件指纹: {user_data[0][:16] + '****'}")
                    print(f"  软件版本: {user_data[1]}")
                    print(f"  最后登录: {user_data[2]}")
                    print(f"  登录次数: {user_data[3]}")
                else:
                    print(f"\n👤 用户信息: 暂无用户使用此卡密")
            else:
                print(f"❌ 未找到卡密: {license_key}")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ 查询失败: {e}")
    
    def show_dashboard(self):
        """显示管理面板"""
        print("=" * 60)
        print("🎯 VideoTrans 管理面板")
        print("=" * 60)
        
        # 服务器状态
        if self.test_connection():
            stats = self.get_system_stats()
            if stats:
                print(f"\n📊 系统统计 (更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
                license_stats = stats.get('license_stats', {})
                user_stats = stats.get('user_stats', {})
                
                print(f"  📋 卡密总数: {license_stats.get('total', 0)}")
                print(f"  🟢 已激活: {license_stats.get('active', 0)}")
                print(f"  🟡 未使用: {license_stats.get('unused', 0)}")
                print(f"  🔴 已过期: {license_stats.get('expired', 0)}")
                print(f"  👥 用户总数: {user_stats.get('total', 0)}")
                print(f"  🔥 7日活跃: {user_stats.get('active_last_7_days', 0)}")
        
        # 数据库详情
        self.view_database_direct()

def main():
    """主菜单"""
    admin = VideoTransAdmin()
    
    while True:
        print("\n" + "=" * 50)
        print("🛠️  VideoTrans 管理工具")
        print("=" * 50)
        print("1. 📊 查看系统状态")
        print("2. 🎫 生成新卡密")
        print("3. 🔍 查看数据库详情")
        print("4. 🔎 检查特定卡密")
        print("5. 🌐 打开Web管理界面")
        print("6. ❌ 退出")
        print("-" * 50)
        
        try:
            choice = input("请选择功能 (1-6): ").strip()
            
            if choice == '1':
                admin.show_dashboard()
            
            elif choice == '2':
                print("\n🎫 生成卡密")
                print("可选类型: 7d, 30d, 90d, 365d")
                key_type = input("请输入卡密类型 (默认30d): ").strip() or '30d'
                
                try:
                    quantity = int(input("请输入生成数量 (默认1): ").strip() or '1')
                    if quantity > 50:
                        print("⚠️ 单次生成数量不能超过50个")
                        continue
                except ValueError:
                    print("❌ 数量必须是数字")
                    continue
                
                admin.generate_licenses(key_type, quantity)
            
            elif choice == '3':
                admin.view_database_direct()
            
            elif choice == '4':
                license_key = input("\n请输入要查询的卡密: ").strip()
                if license_key:
                    admin.check_license_status(license_key)
                else:
                    print("❌ 卡密不能为空")
            
            elif choice == '5':
                print(f"\n🌐 Web管理界面地址: {admin.server_url}")
                print("💡 管理员令牌: 42068654891")
                try:
                    import webbrowser
                    webbrowser.open(admin.server_url)
                    print("✅ 已在默认浏览器中打开")
                except:
                    print("⚠️ 无法自动打开浏览器，请手动访问上述地址")
            
            elif choice == '6':
                print("👋 再见！")
                break
            
            else:
                print("❌ 无效选择，请输入 1-6")
        
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，退出程序")
            break
        except Exception as e:
            print(f"❌ 操作失败: {e}")

if __name__ == "__main__":
    try:
        # 检查依赖
        try:
            import tabulate
        except ImportError:
            print("⚠️ 正在安装 tabulate 包...")
            import subprocess
            subprocess.run([sys.executable, "-m", "pip", "install", "tabulate"], check=True)
            import tabulate
        
        main()
    except Exception as e:
        print(f"❌ 程序启动失败: {e}")
        input("按回车键退出...") 