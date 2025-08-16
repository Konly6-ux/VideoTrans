#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试统计数据调试
"""

import sys
import os
import sqlite3
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_stats():
    """测试统计数据"""
    try:
        db_path = Path("deployment/server/videotrans_local.db")
        
        if not db_path.exists():
            print("❌ 数据库文件不存在")
            return
        
        print(f"✅ 数据库文件存在: {db_path}")
        
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # 卡密统计
        cursor.execute("SELECT COUNT(*) FROM licenses")
        total_licenses = cursor.fetchone()[0]
        print(f"📊 总卡密数: {total_licenses}")
        
        cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'used' OR status = 'active'")
        used_licenses = cursor.fetchone()[0]
        print(f"📊 已激活卡密数: {used_licenses}")
        
        cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'unused'")
        unused_licenses = cursor.fetchone()[0]
        print(f"📊 未使用卡密数: {unused_licenses}")
        
        cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'expired'")
        expired_licenses = cursor.fetchone()[0]
        print(f"📊 已过期卡密数: {expired_licenses}")
        
        # 查看所有状态分布
        cursor.execute("SELECT status, COUNT(*) FROM licenses GROUP BY status")
        status_distribution = cursor.fetchall()
        print(f"📊 状态分布: {status_distribution}")
        
        # 用户统计 - 从usage_stats表统计
        cursor.execute("SELECT COUNT(DISTINCT license_key) FROM usage_stats")
        total_users = cursor.fetchone()[0]
        print(f"📊 用户总数: {total_users}")
        
        cursor.execute("""
            SELECT COUNT(DISTINCT license_key) FROM usage_stats 
            WHERE check_time >= datetime('now', '-7 days')
        """)
        active_last_7_days = cursor.fetchone()[0]
        print(f"📊 7日活跃用户数: {active_last_7_days}")
        
        # 查看usage_stats表是否有数据
        cursor.execute("SELECT COUNT(*) FROM usage_stats")
        usage_stats_count = cursor.fetchone()[0]
        print(f"📊 usage_stats表记录数: {usage_stats_count}")
        
        if usage_stats_count > 0:
            cursor.execute("SELECT * FROM usage_stats LIMIT 3")
            sample_usage = cursor.fetchall()
            print(f"📊 usage_stats样本数据: {sample_usage}")
        
        conn.close()
        
        print("\n✅ 统计数据测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_stats() 