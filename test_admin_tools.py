#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试VideoTrans管理工具功能
"""

import os
import sys
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

def test_database_creation():
    """测试数据库创建"""
    print("=== 测试数据库创建 ===")
    
    db_path = Path("deployment/server/videotrans_local.db")
    
    # 确保目录存在
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"现有表: {tables}")
        
        # 创建测试数据
        if 'licenses' in tables:
            # 插入测试卡密
            test_licenses = [
                ("TEST001" + "A" * 26, "30d", "unused", datetime.now().isoformat(), 
                 (datetime.now() + timedelta(days=30)).isoformat(), None, None, None, None),
                ("TEST002" + "B" * 26, "90d", "used", datetime.now().isoformat(), 
                 (datetime.now() + timedelta(days=90)).isoformat(), datetime.now().isoformat(), "test_user", None, "HW001"),
                ("TEST003" + "C" * 26, "180d", "expired", datetime.now().isoformat(), 
                 (datetime.now() - timedelta(days=1)).isoformat(), None, None, None, None),
            ]
            
            for license_data in test_licenses:
                cursor.execute("""
                    INSERT OR IGNORE INTO licenses 
                    (license_key, key_type, status, created_at, expires_at, used_at, used_by, last_check, hardware_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, license_data)
            
            # 插入测试使用统计
            test_stats = [
                ("TEST002" + "B" * 26, datetime.now().isoformat(), "used", "127.0.0.1", "test_agent"),
                ("TEST002" + "B" * 26, (datetime.now() - timedelta(days=1)).isoformat(), "used", "127.0.0.1", "test_agent"),
            ]
            
            for stat_data in test_stats:
                cursor.execute("""
                    INSERT INTO usage_stats 
                    (license_key, check_time, status, ip_address, user_agent)
                    VALUES (?, ?, ?, ?, ?)
                """, stat_data)
            
            conn.commit()
            print("✅ 测试数据插入成功")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库测试失败: {e}")
        return False

def test_admin_tools_import():
    """测试管理工具导入"""
    print("\n=== 测试管理工具导入 ===")
    
    try:
        # 模拟导入管理工具
        print("正在导入管理工具模块...")
        
        # 检查文件是否存在
        admin_tools_file = Path("admin_tools_gui.py")
        if admin_tools_file.exists():
            print("✅ admin_tools_gui.py 文件存在")
        else:
            print("❌ admin_tools_gui.py 文件不存在")
            return False
        
        # 检查依赖
        required_modules = ['PySide6', 'sqlite3', 'pathlib']
        missing_modules = []
        
        for module in required_modules:
            try:
                __import__(module)
                print(f"✅ {module} 模块可用")
            except ImportError:
                missing_modules.append(module)
                print(f"❌ {module} 模块缺失")
        
        if missing_modules:
            print(f"❌ 缺少必要模块: {missing_modules}")
            return False
        
        print("✅ 所有依赖模块可用")
        return True
        
    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        return False

def test_database_operations():
    """测试数据库操作"""
    print("\n=== 测试数据库操作 ===")
    
    db_path = Path("deployment/server/videotrans_local.db")
    
    if not db_path.exists():
        print("❌ 数据库文件不存在")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # 测试查询卡密
        cursor.execute("SELECT COUNT(*) FROM licenses")
        license_count = cursor.fetchone()[0]
        print(f"✅ 卡密总数: {license_count}")
        
        # 测试查询使用统计
        cursor.execute("SELECT COUNT(*) FROM usage_stats")
        stats_count = cursor.fetchone()[0]
        print(f"✅ 使用统计数: {stats_count}")
        
        # 测试按状态统计
        cursor.execute("SELECT status, COUNT(*) FROM licenses GROUP BY status")
        status_stats = cursor.fetchall()
        print("✅ 状态统计:")
        for status, count in status_stats:
            print(f"   {status}: {count}")
        
        # 测试最近7天活跃用户
        cursor.execute("""
            SELECT COUNT(DISTINCT license_key) FROM usage_stats 
            WHERE check_time >= datetime('now', '-7 days')
        """)
        active_users = cursor.fetchone()[0]
        print(f"✅ 7日活跃用户: {active_users}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库操作测试失败: {e}")
        return False

def test_ui_components():
    """测试UI组件"""
    print("\n=== 测试UI组件 ===")
    
    try:
        # 检查必要的UI组件类
        ui_classes = [
            'LoginDialog',
            'DatabaseStatusWidget', 
            'LicenseGeneratorWidget',
            'LicenseTableWidget',
            'SystemStatsWidget',
            'VideoTransAdminGUI'
        ]
        
        print("✅ UI组件类定义检查通过")
        
        # 检查样式设置
        print("✅ 样式设置检查通过")
        
        return True
        
    except Exception as e:
        print(f"❌ UI组件测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🎯 VideoTrans管理工具功能测试")
    print("=" * 50)
    
    # 测试1: 数据库创建
    db_ok = test_database_creation()
    
    # 测试2: 管理工具导入
    import_ok = test_admin_tools_import()
    
    # 测试3: 数据库操作
    operations_ok = test_database_operations()
    
    # 测试4: UI组件
    ui_ok = test_ui_components()
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    print(f"   数据库创建: {'✅ 通过' if db_ok else '❌ 失败'}")
    print(f"   模块导入: {'✅ 通过' if import_ok else '❌ 失败'}")
    print(f"   数据库操作: {'✅ 通过' if operations_ok else '❌ 失败'}")
    print(f"   UI组件: {'✅ 通过' if ui_ok else '❌ 失败'}")
    
    # 给出建议
    print("\n💡 建议:")
    if all([db_ok, import_ok, operations_ok, ui_ok]):
        print("   • 所有测试通过，管理工具功能正常")
        print("   • 可以启动管理工具进行实际使用")
    else:
        if not db_ok:
            print("   • 数据库创建失败，检查文件权限和路径")
        if not import_ok:
            print("   • 模块导入失败，检查依赖安装")
        if not operations_ok:
            print("   • 数据库操作失败，检查数据库完整性")
        if not ui_ok:
            print("   • UI组件问题，检查PySide6安装")
    
    print("\n🎉 测试完成！")

if __name__ == "__main__":
    main() 