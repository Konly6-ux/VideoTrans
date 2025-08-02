#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复数据库表结构
"""

import sqlite3
from pathlib import Path

def fix_database_schema():
    """修复数据库表结构"""
    db_path = Path("deployment/server/videotrans_local.db")
    
    if not db_path.exists():
        print("数据库文件不存在，无法修复")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # 检查licenses表结构
        cursor.execute("PRAGMA table_info(licenses)")
        columns = [col[1] for col in cursor.fetchall()]
        
        print("当前licenses表字段:", columns)
        
        # 检查并添加缺失的字段
        missing_columns = []
        
        if 'used_at' not in columns:
            missing_columns.append('used_at')
        
        if 'used_by' not in columns:
            missing_columns.append('used_by')
        
        if missing_columns:
            print(f"发现缺失字段: {missing_columns}")
            
            # 添加缺失的字段
            for column in missing_columns:
                if column == 'used_at':
                    cursor.execute("ALTER TABLE licenses ADD COLUMN used_at TEXT")
                    print("已添加 used_at 字段")
                elif column == 'used_by':
                    cursor.execute("ALTER TABLE licenses ADD COLUMN used_by TEXT")
                    print("已添加 used_by 字段")
            
            conn.commit()
            print("数据库表结构修复完成")
        else:
            print("数据库表结构正常，无需修复")
        
        # 检查usage_stats表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='usage_stats'")
        if not cursor.fetchone():
            print("创建usage_stats表...")
            cursor.execute("""
                CREATE TABLE usage_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    license_key TEXT NOT NULL,
                    check_time TEXT NOT NULL,
                    status TEXT NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT
                )
            """)
            conn.commit()
            print("usage_stats表创建完成")
        else:
            print("usage_stats表已存在")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"修复数据库结构失败: {e}")
        return False

if __name__ == "__main__":
    print("开始修复数据库结构...")
    success = fix_database_schema()
    if success:
        print("数据库结构修复成功！")
    else:
        print("数据库结构修复失败！") 