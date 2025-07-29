#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 管理工具
用于查看和维护卡密系统
"""

import requests
import json
import sys

import os

# 设置控制台编码为UTF-8
if sys.platform.startswith('win'):
    import locale
    import codecs
    # 设置标准输出编码
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
import sqlite3
import os
import getpass
import csv
from datetime import datetime, timedelta
from pathlib import Path

# 安全导入 tabulate
try:
    from tabulate import tabulate
except ImportError:
    def tabulate(data, headers=None, tablefmt='grid'):
        """简单的表格显示函数，当 tabulate 不可用时使用"""
        if not data:
            return "无数据"
        
        # 计算列宽
        if headers:
            all_rows = [headers] + data
        else:
            all_rows = data
        
        col_widths = []
        for i in range(len(all_rows[0])):
            max_width = max(len(str(row[i])) for row in all_rows)
            col_widths.append(max_width)
        
        # 生成表格
        result = []
        for i, row in enumerate(all_rows):
            row_str = " | ".join(str(cell).ljust(col_widths[j]) for j, cell in enumerate(row))
            result.append(row_str)
            if i == 0 and headers:  # 添加分隔线
                separator = "-+-".join("-" * width for width in col_widths)
                result.append(separator)
        
        return "\n".join(result)

# 添加videotrans模块路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'videotrans'))

try:
    from videotrans.license.server_manager import LocalServerManager
except ImportError:
    # 如果无法导入，创建一个简单的替代类
    class LocalServerManager:
        def __init__(self):
            self.server_url = "http://localhost:5000"
        
        def ensure_server_running(self):
            return False
        
        def is_server_running(self):
            try:
                import requests
                response = requests.get(f"{self.server_url}/api/v1/health", timeout=2)
                return response.status_code == 200
            except:
                return False

class VideoTransAdmin:
    def __init__(self):
        self.server_url = "http://localhost:5000"
        self.admin_token = "42068654891"
        self.db_path = Path("deployment/server/videotrans_local.db")
        
        # 初始化服务器管理器
        self.server_manager = LocalServerManager()
        
        # 确保服务器运行
        self._ensure_server_running()
    
    def _ensure_server_running(self):
        """确保本地服务器运行"""
        try:
            print("检查本地授权服务器状态...")
            if not self.server_manager.is_server_running():
                print("[START] 正在启动本地授权服务器...")
                print("请稍等，服务器启动需要一些时间...")
                
                # 使用start_server方法，它内部已经有15秒的等待和重试逻辑
                success = self.server_manager.start_server()
                
                if success:
                    print("[OK] 本地授权服务器启动成功")
                    print("服务器已就绪，可以继续使用管理工具")
                    
                    # 额外验证一次服务器状态
                    if self.server_manager.is_server_running():
                        print("[SEARCH] 服务器状态验证通过")
                    else:
                        print("[WARN] 服务器状态验证失败，但启动过程已完成")
                else:
                    print("[WARN] 本地授权服务器启动失败")
                    print("可能原因：")
                    print("  1. 端口5000被其他程序占用")
                    print("  2. 服务器脚本文件缺失")
                    print("  3. Python环境或依赖问题")
                    print("\n将使用直接数据库访问模式")
                    print("您仍然可以使用数据库直接访问功能")
            else:
                print("[OK] 本地授权服务器已运行")
        except Exception as e:
            print(f"[WARN] 服务器管理出错: {e}")
            print("将使用直接数据库访问模式")
            print("您仍然可以使用数据库直接访问功能")
    
    def test_connection(self):
        """测试服务器连接"""
        try:
            response = requests.get(f"{self.server_url}/", timeout=5)
            if response.status_code == 200:
                print("[OK] 服务器连接正常")
                return True
            else:
                print(f"[WARN] 服务器响应异常: {response.status_code}")
                return False
        except Exception as e:
            print(f"[ERROR] 服务器连接失败: {e}")
            return False
    
    def get_system_stats(self):
        """获取系统统计"""
        try:
            response = requests.get(f"{self.server_url}/api/v1/stats",
                                  headers={'Authorization': self.admin_token})
            if response.status_code == 200:
                return response.json()
            else:
                print(f"[ERROR] 获取统计失败: {response.text}")
                return None
        except Exception as e:
            print(f"[ERROR] 统计请求异常: {e}")
            return None
    
    def generate_licenses(self, key_type='30d', quantity=1):
        """生成卡密"""
        try:
            response = requests.post(f"{self.server_url}/api/v1/license/generate",
                headers={'Authorization': self.admin_token, 'Content-Type': 'application/json'},
                json={'key_type': key_type, 'quantity': quantity})
            
            if response.status_code == 200:
                result = response.json()
                print(f"[OK] 成功生成 {quantity} 个 {key_type} 卡密:")
                for license_key in result.get('licenses', []):
                    print(f"  📋 {license_key}")
                return result.get('licenses', [])
            else:
                print(f"[ERROR] 生成失败: {response.text}")
                return []
        except Exception as e:
            print(f"[ERROR] 生成请求失败: {e}")
            return []
    
    def view_database_direct(self, export_to_file=False):
        """直接查看数据库内容"""
        if not self.db_path.exists():
            print(f"[ERROR] 数据库文件不存在: {self.db_path}")
            return
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 查看卡密表 - 增强版本
            print("\n📋 卡密详细信息:")
            cursor.execute("""
                SELECT license_key, key_type, status, hardware_id,
                       activated_at, expires_at, created_at, last_check
                FROM licenses 
                ORDER BY created_at DESC
            """)
            
            licenses = cursor.fetchall()
            if licenses:
                headers = ['卡密', '类型', '状态', '剩余天数', '总有效期', '激活时间', '过期时间', '创建时间', '硬件绑定']
                table_data = []
                export_data = []  # 用于导出的完整数据
                
                current_time = datetime.utcnow()
                
                for license_data in licenses:
                    license_key = license_data[0]
                    key_type = license_data[1]
                    status = license_data[2]
                    hardware_id = license_data[3]
                    activated_at = license_data[4]
                    expires_at = license_data[5]
                    created_at = license_data[6]
                    last_check = license_data[7]
                    
                    # 对卡密进行脱敏处理
                    masked_key = license_key[:8] + '****' + license_key[-4:] if len(license_key) > 12 else license_key
                    
                    # 计算剩余天数
                    days_remaining = "-"
                    total_days = "-"
                    if expires_at:
                        try:
                            expires_dt = datetime.fromisoformat(expires_at.replace('Z', '').replace('+00:00', ''))
                            days_remaining = (expires_dt - current_time).days
                            if days_remaining < 0:
                                days_remaining = f"已过期{abs(days_remaining)}天"
                            else:
                                days_remaining = f"{days_remaining}天"
                        except:
                            days_remaining = "解析错误"
                    
                    # 计算总有效期
                    if activated_at and expires_at:
                        try:
                            activated_dt = datetime.fromisoformat(activated_at.replace('Z', '').replace('+00:00', ''))
                            expires_dt = datetime.fromisoformat(expires_at.replace('Z', '').replace('+00:00', ''))
                            total_days = f"{(expires_dt - activated_dt).days}天"
                        except:
                            total_days = "解析错误"
                    elif key_type:
                        # 根据类型推断总有效期
                        type_days = {'7d': 7, '30d': 30, '90d': 90, '365d': 365}
                        total_days = f"{type_days.get(key_type, '未知')}天" if key_type in type_days else "未知"
                    
                    # 硬件绑定状态
                    hardware_status = "已绑定" if hardware_id else "未绑定"
                    
                    # 显示用的行数据
                    row = [
                        masked_key,
                        key_type or '-',
                        status or '-',
                        days_remaining,
                        total_days,
                        activated_at[:19] if activated_at else '未激活',
                        expires_at[:19] if expires_at else '未设置',
                        created_at[:19] if created_at else '-',
                        hardware_status
                    ]
                    table_data.append(row)
                    
                    # 导出用的完整数据（不脱敏）
                    if export_to_file:
                        export_row = [
                            license_key,  # 完整卡密
                            key_type or '-',
                            status or '-',
                            days_remaining,
                            total_days,
                            activated_at or '未激活',
                            expires_at or '未设置',
                            created_at or '-',
                            hardware_id[:16] + '****' if hardware_id else '未绑定',  # 硬件ID部分脱敏
                            last_check or '从未检查'
                        ]
                        export_data.append(export_row)
                
                print(tabulate(table_data, headers=headers, tablefmt='grid'))
                
                # 统计信息
                total_count = len(licenses)
                active_count = len([l for l in licenses if l[2] == 'active'])
                unused_count = len([l for l in licenses if l[2] == 'unused'])
                expired_count = len([l for l in licenses if l[2] == 'expired'])
                
                print(f"\n[STATS] 卡密统计:")
                print(f"  总数: {total_count} | 已激活: {active_count} | 未使用: {unused_count} | 已过期: {expired_count}")
                
                # 导出到文件
                if export_to_file and export_data:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"license_report_{timestamp}.csv"
                    
                    export_headers = ['卡密', '类型', '状态', '剩余天数', '总有效期', '激活时间', '过期时间', '创建时间', '硬件绑定', '最后检查']
                    
                    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                        writer = csv.writer(csvfile)
                        writer.writerow(export_headers)
                        writer.writerows(export_data)
                    
                    print(f"\n📄 已导出到文件: {filename}")
                    
            else:
                print("  [NOTE] 暂无卡密记录")
            
            # 查看用户表
            print("\n👥 用户信息:")
            cursor.execute("""
                SELECT hardware_id, license_key, software_version, 
                       last_login, login_count, created_at 
                FROM users 
                ORDER BY last_login DESC LIMIT 15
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
                print(f"\n👥 用户统计: 总用户数 {len(users)}")
            else:
                print("  [NOTE] 暂无用户记录")
            
            conn.close()
            
        except Exception as e:
            print(f"[ERROR] 数据库查询失败: {e}")
            import traceback
            traceback.print_exc()
    
    def check_license_status(self, license_key):
        """检查特定卡密状态"""
        if not self.db_path.exists():
            print(f"[ERROR] 数据库文件不存在")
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
                print(f"\n[SEARCH] 卡密详情: {license_key}")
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
                print(f"[ERROR] 未找到卡密: {license_key}")
            
            conn.close()
            
        except Exception as e:
            print(f"[ERROR] 查询失败: {e}")
    
    def show_dashboard(self):
        """显示管理面板"""
        print("=" * 60)
        print("[AIM] VideoTrans 管理面板")
        print("=" * 60)
        
        # 服务器状态
        if self.test_connection():
            stats = self.get_system_stats()
            if stats:
                print(f"\n[STATS] 系统统计 (更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
                license_stats = stats.get('license_stats', {})
                user_stats = stats.get('user_stats', {})
                
                print(f"  📋 卡密总数: {license_stats.get('total', 0)}")
                print(f"  🟢 已激活: {license_stats.get('active', 0)}")
                print(f"  🟡 未使用: {license_stats.get('unused', 0)}")
                print(f"  🔴 已过期: {license_stats.get('expired', 0)}")
                print(f"  👥 用户总数: {user_stats.get('total', 0)}")
                print(f"  [HOT] 7日活跃: {user_stats.get('active_last_7_days', 0)}")
        
        # 数据库详情
        self.view_database_direct()

def verify_admin_password():
    """验证管理员密码"""
    admin_password = "42068654891"
    max_attempts = 3
    
    print("[SECURE] VideoTrans 管理工具")
    print("请输入管理员密码以继续:")
    
    for attempt in range(max_attempts):
        try:
            password = getpass.getpass("密码: ")
            if password == admin_password:
                print("[OK] 密码验证成功")
                return True
            else:
                remaining = max_attempts - attempt - 1
                if remaining > 0:
                    print(f"[ERROR] 密码错误，还有 {remaining} 次尝试机会")
                else:
                    print("[ERROR] 密码错误次数过多，程序退出")
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，退出程序")
            return False
        except Exception as e:
            print(f"[ERROR] 输入错误: {e}")
    
    return False

def main():
    """主菜单"""
    # 验证管理员密码
    if not verify_admin_password():
        return
    
    print("\n[SUCCESS] 欢迎使用 VideoTrans 管理工具")
    
    try:
        admin = VideoTransAdmin()
    except Exception as e:
        print(f"[ERROR] 初始化管理工具失败: {e}")
        input("按回车键退出...")
        return
    
    while True:
        print("\n" + "=" * 50)
        print("[TOOLS]  VideoTrans 管理工具")
        print("=" * 50)
        print("1. [STATS] 查看系统状态")
        print("2. 🎫 生成新卡密")
        print("3. [SEARCH] 查看数据库详情")
        print("4. 📋 查看数据库详情并导出表格")
        print("5. 🔎 检查特定卡密")
        print("6. [WEB] 打开Web管理界面")
        print("7. [ERROR] 退出")
        print("-" * 50)
        
        try:
            choice = input("请选择功能 (1-7): ").strip()
            
            if choice == '1':
                admin.show_dashboard()
            
            elif choice == '2':
                print("\n🎫 生成卡密")
                print("可选类型: 7d, 30d, 90d, 365d")
                key_type = input("请输入卡密类型 (默认30d): ").strip() or '30d'
                
                try:
                    quantity = int(input("请输入生成数量 (默认1): ").strip() or '1')
                    if quantity > 50:
                        print("[WARN] 单次生成数量不能超过50个")
                        continue
                except ValueError:
                    print("[ERROR] 数量必须是数字")
                    continue
                
                admin.generate_licenses(key_type, quantity)
            
            elif choice == '3':
                admin.view_database_direct()
            
            elif choice == '4':
                admin.view_database_direct(export_to_file=True)
            
            elif choice == '5':
                license_key = input("\n请输入要查询的卡密: ").strip()
                if license_key:
                    admin.check_license_status(license_key)
                else:
                    print("[ERROR] 卡密不能为空")
            
            elif choice == '6':
                print(f"\n[WEB] Web管理界面地址: {admin.server_url}")
                print("[TIP] 管理员令牌: 42068654891")
                try:
                    import webbrowser
                    webbrowser.open(admin.server_url)
                    print("[OK] 已在默认浏览器中打开")
                except:
                    print("[WARN] 无法自动打开浏览器，请手动访问上述地址")
            
            elif choice == '7':
                print("👋 再见！")
                break
            
            else:
                print("[ERROR] 无效选择，请输入 1-7")
        
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，退出程序")
            break
        except Exception as e:
            print(f"[ERROR] 操作失败: {e}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[ERROR] 程序启动失败: {e}")
        input("按回车键退出...")