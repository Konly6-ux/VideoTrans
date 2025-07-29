#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 卡密系统完整测试脚本
"""

import requests
import json
import time
import sys
import subprocess
from pathlib import Path

def test_server_connection():
    """测试服务器连接"""
    print("[SEARCH] 测试服务器连接...")
    try:
        response = requests.get('http://localhost:5000', timeout=5)
        if response.status_code == 200:
            print("[OK] 服务器运行正常")
            return True
        else:
            print(f"[WARN] 服务器响应异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] 服务器连接失败: {e}")
        return False

def test_license_generation():
    """测试卡密生成"""
    print("\n🎫 测试卡密生成...")
    try:
        response = requests.post('http://localhost:5000/api/v1/license/generate',
            headers={'Authorization': '42068654891', 'Content-Type': 'application/json'},
            json={'key_type': '30d', 'quantity': 3})
        
        if response.status_code == 200:
            result = response.json()
            print("[OK] 卡密生成成功:")
            licenses = result.get('licenses', [])
            for license_key in licenses:
                print(f"  📋 {license_key}")
            return licenses
        else:
            print(f"[ERROR] 生成失败: {response.text}")
            return []
    except Exception as e:
        print(f"[ERROR] 生成请求失败: {e}")
        return []

def test_license_verification(license_key):
    """测试卡密验证"""
    print(f"\n[SECURE] 测试卡密验证: {license_key}")
    
    # 模拟硬件信息
    hardware_info = {
        'system': 'Windows',
        'machine': 'AMD64',
        'processor': 'Intel64 Family 6 Model 158 Stepping 10, GenuineIntel',
        'cpu': 'BFEBFBFF000906EA',
        'motherboard': 'Default string',
        'disk_serial': 'TestSerial123',
        'uuid': '12345678901234567890'
    }
    
    try:
        response = requests.post('http://localhost:5000/api/v1/license/verify',
            headers={'Content-Type': 'application/json'},
            json={
                'license_key': license_key,
                'hardware_info': hardware_info,
                'software_version': '1.0'
            })
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"[OK] 验证成功: {result.get('message')}")
                print(f"   剩余天数: {result.get('days_remaining')} 天")
                print(f"   过期时间: {result.get('expires_at')}")
                return True
            else:
                print(f"[ERROR] 验证失败: {result.get('error')}")
                return False
        else:
            result = response.json()
            print(f"[ERROR] 验证请求失败: {result.get('error')}")
            return False
    except Exception as e:
        print(f"[ERROR] 验证请求异常: {e}")
        return False

def test_system_stats():
    """测试系统统计"""
    print("\n[STATS] 测试系统统计...")
    try:
        response = requests.get('http://localhost:5000/api/v1/stats',
            headers={'Authorization': '42068654891'})
        
        if response.status_code == 200:
            result = response.json()
            print("[OK] 统计信息获取成功:")
            license_stats = result.get('license_stats', {})
            user_stats = result.get('user_stats', {})
            
            print(f"   📋 卡密总数: {license_stats.get('total', 0)}")
            print(f"   🟢 已激活: {license_stats.get('active', 0)}")
            print(f"   🟡 未使用: {license_stats.get('unused', 0)}")
            print(f"   🔴 已过期: {license_stats.get('expired', 0)}")
            print(f"   👥 用户总数: {user_stats.get('total', 0)}")
            print(f"   [HOT] 7日活跃: {user_stats.get('active_last_7_days', 0)}")
            return True
        else:
            print(f"[ERROR] 统计请求失败: {response.text}")
            return False
    except Exception as e:
        print(f"[ERROR] 统计请求异常: {e}")
        return False

def test_update_check():
    """测试更新检查"""
    print("\n[REFRESH] 测试更新检查...")
    try:
        response = requests.get('http://localhost:5000/api/v1/update/check',
            params={'version': '1.0'})
        
        if response.status_code == 200:
            result = response.json()
            if result.get('has_update'):
                print(f"[OK] 发现更新: {result.get('latest_version')}")
                print(f"   下载地址: {result.get('download_url')}")
                print(f"   更新说明: {result.get('update_description')}")
            else:
                print("[OK] 当前已是最新版本")
            return True
        else:
            print(f"[ERROR] 更新检查失败: {response.text}")
            return False
    except Exception as e:
        print(f"[ERROR] 更新检查异常: {e}")
        return False

def main():
    """主测试函数"""
    print("[START] VideoTrans卡密系统完整测试")
    print("=" * 50)
    
    # 检查服务器状态
    if not test_server_connection():
        print("\n[ERROR] 服务器未启动，请先运行: python deployment/server/app_local.py")
        return False
    
    # 生成测试卡密
    test_licenses = test_license_generation()
    if not test_licenses:
        print("\n[ERROR] 卡密生成失败，无法进行后续测试")
        return False
    
    # 验证第一个卡密
    if test_licenses:
        test_license = test_licenses[0]
        if not test_license_verification(test_license):
            print(f"\n[ERROR] 卡密 {test_license} 验证失败")
        
        # 再次验证同一个卡密（测试硬件绑定）
        print(f"\n[REFRESH] 重复验证同一卡密（测试硬件绑定）...")
        test_license_verification(test_license)
    
    # 测试系统统计
    test_system_stats()
    
    # 测试更新检查
    test_update_check()
    
    print("\n" + "=" * 50)
    print("[SUCCESS] 测试完成！")
    print("\n📋 可用的测试卡密:")
    print("  Kun-TEST-0001-DEMO (7天)")
    print("  Kun-TEST-0002-DEMO (30天)")
    print("  Kun-TEST-0003-DEMO (90天)")
    print("  Kun-TEST-0004-DEMO (365天)")
    print("  Kun-ADMIN-MASTER-42068654891 (365天)")
    
    for license_key in test_licenses:
        print(f"  {license_key} (30天)")
    
    print("\n[TIP] 现在你可以:")
    print("  1. 运行 'python sp.py' 测试客户端")
    print("  2. 在弹出的对话框中输入上述任一卡密进行测试")
    print("  3. 测试离线验证功能")
    
    return True

if __name__ == "__main__":
    main() 