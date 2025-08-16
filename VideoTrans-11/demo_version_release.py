#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版本发布演示脚本
自动演示完整的版本发布流程
"""

import os
import sys
import time
from pathlib import Path
from version_release_manager import VersionReleaseManager

def demo_version_release():
    """演示版本发布流程"""
    print("[CINEMA] VideoTrans 版本发布演示")
    print("="*50)
    
    # 创建版本发布管理器
    manager = VersionReleaseManager()
    
    print(f"📋 当前版本: {manager.get_current_version()}")
    print(f"[TIP] 建议下一版本: {manager.get_next_version()}")
    print()
    
    # 演示版本发布
    demo_versions = [
        {
            "version": "1.4",
            "description": "新增智能语音识别功能\n优化性能监控系统\n修复已知问题\n提升用户体验",
            "is_force": False
        },
        {
            "version": "1.5",
            "description": "重大安全更新\n修复关键安全漏洞\n增强系统稳定性\n必须立即更新",
            "is_force": True
        }
    ]
    
    for i, demo_version in enumerate(demo_versions, 1):
        print(f"[START] 演示 {i}: 发布版本 {demo_version['version']}")
        print("-" * 40)
        
        print(f"[NOTE] 版本号: {demo_version['version']}")
        print(f"📄 更新描述:\n{demo_version['description']}")
        print(f"[WARN] 强制更新: {'是' if demo_version['is_force'] else '否'}")
        print()
        
        # 创建发布包
        print("🔨 开始创建发布包...")
        zip_path = manager.create_release_package(
            version=demo_version['version'],
            description=demo_version['description'],
            is_force_update=demo_version['is_force']
        )
        
        if zip_path:
            print(f"[OK] 发布包创建成功: {zip_path}")
            
            # 显示文件信息
            file_size = zip_path.stat().st_size
            print(f"[PACKAGE] 文件大小: {file_size} 字节 ({file_size / 1024 / 1024:.2f} MB)")
            
            # 显示服务器配置
            print("[CONFIG] 服务器配置已更新")
            print(f"[WEB] 下载地址: http://localhost:8080/download/VideoTrans_v{demo_version['version']}.zip")
        else:
            print("[ERROR] 发布包创建失败")
        
        print()
        
        # 等待一下再继续下一个演示
        if i < len(demo_versions):
            print("⏳ 等待 3 秒后继续下一个演示...")
            time.sleep(3)
            print()
    
    # 显示发布历史
    print("📚 发布历史记录:")
    print("-" * 40)
    history = manager.get_release_history()
    
    if history:
        for record in history[:5]:  # 显示最近5个版本
            version = record.get('version', '未知')
            date = record.get('date', '').split('T')[0] if record.get('date') else '未知'
            is_force = record.get('is_force_update', False)
            file_size = record.get('file_size', 0)
            
            print(f"📌 版本 {version} - {date} - {'强制' if is_force else '可选'} - {file_size / 1024 / 1024:.2f} MB")
    else:
        print("暂无发布历史")
    
    print()
    
    # 显示可用版本
    print("[PACKAGE] 可用版本列表:")
    print("-" * 40)
    available_versions = manager.list_available_versions()
    
    if available_versions:
        for version in available_versions:
            print(f"🔖 版本 {version}")
    else:
        print("暂无可用版本")
    
    print()
    
    # 演示回滚功能
    if available_versions and len(available_versions) > 1:
        rollback_version = available_versions[1]  # 回滚到第二新的版本
        print(f"[REFRESH] 演示回滚到版本 {rollback_version}")
        print("-" * 40)
        
        success = manager.rollback_to_version(rollback_version)
        if success:
            print(f"[OK] 成功回滚到版本 {rollback_version}")
            print("[CONFIG] 服务器配置已更新，客户端将下载该版本")
        else:
            print(f"[ERROR] 回滚到版本 {rollback_version} 失败")
        
        print()
    
    print("[SUCCESS] 版本发布演示完成！")
    print()
    print("📖 使用说明:")
    print("1. 启动更新服务器: cd test_update_server && python update_server.py")
    print("2. 运行主程序: python sp.py")
    print("3. 程序会自动检测更新并显示更新对话框")
    print("4. 用户可以选择下载和安装更新")
    print()
    print("🔗 相关文件:")
    print("- 版本发布管理器: version_release_manager.py")
    print("- 完整更新系统: complete_update_system.py")
    print("- 用户下载指南: 用户下载指南.md")
    print("- 维护指南: 版本发布和维护指南.md")

def demo_gui_features():
    """演示GUI功能（如果可用）"""
    try:
        from PySide6.QtWidgets import QApplication
        from version_release_manager import ReleaseManagerGUI
        
        print("[GUI] 启动图形化版本发布管理器...")
        
        app = QApplication(sys.argv)
        window = ReleaseManagerGUI()
        window.show()
        
        print("[OK] 图形化界面已启动")
        print("📋 功能说明:")
        print("- 发布管理: 创建新版本发布包")
        print("- 发布历史: 查看和管理历史版本")
        print("- 配置: 服务器和发布设置")
        
        return app.exec()
        
    except ImportError:
        print("[ERROR] GUI组件不可用，请安装 PySide6")
        print("[TIP] 安装命令: pip install PySide6")
        return False

def main():
    """主函数"""
    if len(sys.argv) > 1 and sys.argv[1] == "--gui":
        # 启动GUI模式
        demo_gui_features()
    else:
        # 命令行演示模式
        demo_version_release()

if __name__ == '__main__':
    main()