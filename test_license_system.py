#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试授权系统功能
"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_test_license():
    """创建测试卡密"""
    db_path = Path("deployment/server/videotrans_local.db")
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # 创建测试卡密
        test_license = "TEST-LICENSE-2024-123456"
        expires_at = (datetime.utcnow() + timedelta(days=365)).isoformat()
        created_at = datetime.utcnow().isoformat()
        
        # 检查卡密是否已存在
        cursor.execute("SELECT license_key FROM licenses WHERE license_key = ?", (test_license,))
        if cursor.fetchone():
            print("测试卡密已存在")
            conn.close()
            return test_license
        
        # 插入测试卡密
        cursor.execute("""
            INSERT INTO licenses (license_key, key_type, status, expires_at, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (test_license, 'test', 'unused', expires_at, created_at))
        
        conn.commit()
        conn.close()
        
        print(f"测试卡密创建成功: {test_license}")
        return test_license
        
    except Exception as e:
        print(f"创建测试卡密失败: {e}")
        return None

def test_license_manager():
    """测试LicenseManager功能"""
    print("=" * 60)
    print("测试LicenseManager功能")
    print("=" * 60)
    
    try:
        from videotrans.license.license_manager import LicenseManager
        
        # 创建LicenseManager实例
        license_manager = LicenseManager()
        print("✅ LicenseManager初始化成功")
        
        # 创建测试卡密
        test_license = create_test_license()
        if not test_license:
            print("❌ 无法创建测试卡密")
            return False
        
        # 测试直连数据库验证
        print(f"\n测试直连数据库验证: {test_license}")
        success, message, remaining_days = license_manager.verify_license_direct(test_license)
        print(f"验证结果: {success}")
        print(f"消息: {message}")
        print(f"剩余天数: {remaining_days}")
        
        if success:
            print("✅ 直连数据库验证成功")
        else:
            print("❌ 直连数据库验证失败")
            return False
        
        # 测试完整验证流程
        print(f"\n测试完整验证流程: {test_license}")
        success, message, remaining_days = license_manager.verify_license(test_license)
        print(f"验证结果: {success}")
        print(f"消息: {message}")
        print(f"剩余天数: {remaining_days}")
        
        if success:
            print("✅ 完整验证流程成功")
        else:
            print("❌ 完整验证流程失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ LicenseManager测试失败: {e}")
        return False

def test_admin_tools():
    """测试管理工具功能"""
    print("=" * 60)
    print("测试管理工具功能")
    print("=" * 60)
    
    try:
        from admin_tools_gui import VideoTransAdmin
        
        # 创建管理工具实例
        admin_tool = VideoTransAdmin()
        print("✅ VideoTransAdmin初始化成功")
        
        # 测试数据库连接
        print("\n测试数据库连接...")
        if admin_tool.test_connection():
            print("✅ 数据库连接成功")
        else:
            print("❌ 数据库连接失败")
            return False
        
        # 测试获取卡密列表
        print("\n测试获取卡密列表...")
        licenses = admin_tool.get_licenses()
        print(f"卡密数量: {len(licenses)}")
        if licenses:
            print("✅ 获取卡密列表成功")
            for license_info in licenses[:3]:  # 显示前3个
                print(f"  - {license_info['license_key']} ({license_info['status']})")
        else:
            print("⚠️ 卡密列表为空")
        
        # 测试获取使用统计
        print("\n测试获取使用统计...")
        stats = admin_tool.get_usage_stats()
        print(f"统计记录数: {len(stats)}")
        print("✅ 获取使用统计成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 管理工具测试失败: {e}")
        return False

def test_main_program_auth():
    """测试主程序授权功能"""
    print("=" * 60)
    print("测试主程序授权功能")
    print("=" * 60)
    
    try:
        # 模拟主程序的授权验证流程
        from videotrans.license.license_manager import LicenseManager
        
        license_manager = LicenseManager()
        
        # 获取测试卡密
        db_path = Path("deployment/server/videotrans_local.db")
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        cursor.execute("SELECT license_key FROM licenses WHERE key_type = 'test' LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            print("❌ 未找到测试卡密")
            return False
        
        test_license = result[0]
        print(f"使用测试卡密: {test_license}")
        
        # 模拟主程序授权验证
        print("\n模拟主程序授权验证...")
        success, message, remaining_days = license_manager.verify_license(test_license)
        
        if success:
            print("✅ 主程序授权验证成功")
            print(f"授权信息: {message}")
            print(f"剩余天数: {remaining_days}")
            
            # 测试缓存功能
            print("\n测试授权缓存...")
            cached_info = license_manager.get_cached_license_info()
            if cached_info:
                print("✅ 授权缓存功能正常")
            else:
                print("⚠️ 授权缓存为空")
            
            return True
        else:
            print("❌ 主程序授权验证失败")
            print(f"错误信息: {message}")
            return False
            
    except Exception as e:
        print(f"❌ 主程序授权测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("授权系统功能测试")
    print("=" * 60)
    
    # 测试LicenseManager
    if not test_license_manager():
        print("❌ LicenseManager测试失败")
        return False
    
    # 测试管理工具
    if not test_admin_tools():
        print("❌ 管理工具测试失败")
        return False
    
    # 测试主程序授权
    if not test_main_program_auth():
        print("❌ 主程序授权测试失败")
        return False
    
    print("=" * 60)
    print("✅ 所有授权系统测试通过！")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 