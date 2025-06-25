#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网络配置修复脚本
解决Hugging Face模型下载的网络问题
"""

import os
import sys

def fix_network_config():
    """修复网络配置"""
    print("🔧 修复VideoTrans网络配置")
    print("=" * 50)
    
    # 1. 清除可能有问题的代理设置
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']
    
    print("🌐 清理代理环境变量...")
    for var in proxy_vars:
        if var in os.environ:
            old_value = os.environ[var]
            del os.environ[var]
            print(f"   移除: {var}={old_value}")
    
    # 2. 设置Hugging Face镜像（如果在中国大陆）
    print("\n🌏 配置Hugging Face镜像...")
    os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
    print("   设置HF镜像: https://hf-mirror.com")
    
    # 3. 禁用SSL验证（如果有证书问题）
    print("\n🔒 配置SSL设置...")
    os.environ['CURL_CA_BUNDLE'] = ''
    os.environ['REQUESTS_CA_BUNDLE'] = ''
    
    # 4. 设置下载超时
    print("\n⏱️ 配置下载超时...")
    os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '300'  # 5分钟超时
    
    print("\n✅ 网络配置修复完成！")
    
    # 5. 测试网络连接
    print("\n🧪 测试网络连接...")
    try:
        import requests
        
        # 测试连接到镜像站
        response = requests.get('https://hf-mirror.com', timeout=10)
        if response.status_code == 200:
            print("✅ 镜像站连接正常")
        else:
            print(f"⚠️ 镜像站响应异常: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 网络测试失败: {e}")
        print("💡 建议检查网络连接或防火墙设置")
    
    return True

if __name__ == "__main__":
    fix_network_config()
    
    print("\n" + "=" * 50)
    print("💡 修复完成后，请重新运行VideoTrans")
    print("🔄 如果问题仍然存在，请使用已下载的本地模型") 