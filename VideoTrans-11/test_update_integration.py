#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新系统集成
"""

import sys
import os
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_auto_server_manager():
    """测试自动服务器管理器"""
    print("[REFRESH] 测试自动服务器管理器...")
    try:
        from auto_server_manager import get_server_manager
        print("[OK] 自动服务器管理器模块导入成功")
        
        # 获取服务器管理器实例
        server_manager = get_server_manager()
        print("[OK] 获取服务器管理器实例成功")
        
        # 启动自动启动服务器
        print("[REFRESH] 启动自动启动服务器...")
        server_results = server_manager.start_all_auto_servers()
        
        print("[STATS] 服务器启动结果:")
        for server_name, result in server_results.items():
            if result is not None:
                status = "[OK] 成功" if result else "[ERROR] 失败"
                print(f"  {server_name}: {status}")
            else:
                print(f"  {server_name}: ⏭️ 跳过（未配置自动启动）")
        
        return server_manager
        
    except Exception as e:
        print(f"[ERROR] 自动服务器管理器测试失败: {e}")
        import traceback
        print(f"详细错误信息: {traceback.format_exc()}")
        return None

def test_complete_update_system(server_manager=None):
    """测试完整更新系统"""
    print("\n[REFRESH] 测试完整更新系统...")
    try:
        from complete_update_system import CompleteUpdateSystem
        print("[OK] 完整更新系统模块导入成功")
        
        # 创建更新系统实例
        print("[REFRESH] 创建更新系统实例...")
        update_system = CompleteUpdateSystem(
            server_url="http://localhost:8080",
            current_version="1.4",
            auto_start_server=True
        )
        print("[OK] 更新系统实例创建成功")
        
        # 检查更新
        print("[REFRESH] 开始检查更新...")
        update_info = update_system.check_for_updates()
        print(f"[PACKAGE] 更新检查结果: {update_info}")
        
        if update_info:
            print(f"   - has_update: {update_info.get('has_update')}")
            print(f"   - latest_version: {update_info.get('latest_version')}")
            print(f"   - is_force_update: {update_info.get('is_force_update')}")
            print(f"   - description: {update_info.get('update_description', 'N/A')[:50]}...")
            
            if update_info.get('has_update'):
                print("🔔 发现新版本，显示更新对话框...")
                # 这里可以测试更新对话框
                # update_success = update_system.show_update_dialog(update_info)
                print("[TIP] 更新对话框测试跳过（避免阻塞）")
        else:
            print("[OK] 当前已是最新版本")
            
        return True
        
    except Exception as e:
        print(f"[ERROR] 完整更新系统测试失败: {e}")
        import traceback
        print(f"详细错误信息: {traceback.format_exc()}")
        return False

def main():
    """主测试函数"""
    print("[START] 开始更新系统集成测试")
    print("=" * 50)
    
    # 测试自动服务器管理器
    server_manager = test_auto_server_manager()
    
    # 测试完整更新系统
    update_success = test_complete_update_system(server_manager)
    
    print("\n" + "=" * 50)
    if update_success:
        print("[OK] 更新系统集成测试完成")
    else:
        print("[ERROR] 更新系统集成测试失败")
    
    # 清理服务器进程
    if server_manager:
        try:
            print("[REFRESH] 清理服务器进程...")
            server_manager.stop_all_servers()
            print("[OK] 服务器进程清理完成")
        except Exception as e:
            print(f"[WARN] 服务器进程清理失败: {e}")

if __name__ == '__main__':
    main()