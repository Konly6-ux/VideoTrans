#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 批量生成卡密脚本
"""

import requests
import json
import time

def generate_bulk_licenses():
    """批量生成卡密"""
    server_url = 'http://localhost:5000'
    admin_token = '42068654891'
    
    # 检查服务器状态
    try:
        response = requests.get(f'{server_url}/', timeout=5)
        if response.status_code != 200:
            print("[ERROR] 服务器未运行，请先启动: python deployment/server/app_local.py")
            return False
    except:
        print("[ERROR] 服务器连接失败，请先启动: python deployment/server/app_local.py")
        return False
    
    print("[AIM] 开始批量生成卡密...")
    
    # 生成不同类型的卡密
    types = [
        ('7d', 30, '7天体验版'),
        ('30d', 30, '30天标准版'), 
        ('90d', 30, '90天专业版'),
        ('365d', 30, '365天企业版')
    ]
    
    total_generated = 0
    
    for key_type, quantity, description in types:
        print(f'\n🎫 正在生成 {description} ({key_type}) - {quantity}个...')
        
        try:
            response = requests.post(f'{server_url}/api/v1/license/generate',
                headers={'Authorization': admin_token, 'Content-Type': 'application/json'},
                json={'key_type': key_type, 'quantity': quantity})
            
            if response.status_code == 200:
                result = response.json()
                licenses = result.get('licenses', [])
                generated_count = len(licenses)
                total_generated += generated_count
                
                print(f'[OK] 成功生成 {generated_count} 个 {key_type} 卡密')
                
                # 显示前3个卡密作为示例
                if licenses:
                    print(f"   示例卡密:")
                    for i, license_key in enumerate(licenses[:3]):
                        print(f"     {i+1}. {license_key}")
                    if len(licenses) > 3:
                        print(f"     ... 还有 {len(licenses)-3} 个")
                        
            else:
                print(f'[ERROR] 生成 {key_type} 失败: {response.text}')
                
        except Exception as e:
            print(f'[ERROR] 请求失败: {e}')
        
        # 稍作延迟避免服务器压力
        time.sleep(0.5)
    
    print(f'\n[SUCCESS] 批量生成完成！总共生成 {total_generated} 个卡密')
    
    # 获取最新统计
    print(f'\n[STATS] 获取最新系统统计...')
    try:
        response = requests.get(f'{server_url}/api/v1/stats',
                              headers={'Authorization': admin_token})
        if response.status_code == 200:
            stats = response.json()
            license_stats = stats.get('license_stats', {})
            
            print(f"📋 当前卡密库存:")
            print(f"   总数: {license_stats.get('total', 0)}")
            print(f"   已激活: {license_stats.get('active', 0)}")
            print(f"   未使用: {license_stats.get('unused', 0)}")
            print(f"   已过期: {license_stats.get('expired', 0)}")
    except:
        print("[WARN] 无法获取统计信息")
    
    return True

if __name__ == "__main__":
    generate_bulk_licenses() 