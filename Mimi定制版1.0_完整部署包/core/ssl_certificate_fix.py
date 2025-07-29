#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SSL证书验证修复模块
解决Mac和Windows系统上的SSL证书验证问题
"""

import os
import sys
import ssl
import urllib3
import requests
import warnings
from pathlib import Path

def disable_ssl_warnings():
    """禁用SSL警告"""
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    warnings.filterwarnings('ignore', message='Unverified HTTPS request')

def create_ssl_context():
    """创建SSL上下文，支持自签名证书"""
    try:
        # 创建SSL上下文
        ssl_context = ssl.create_default_context()
        
        # 在Mac系统上，可能需要特殊处理
        if sys.platform == 'darwin':
            # Mac系统上可能需要禁用证书验证
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
        else:
            # Windows和其他系统
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
        return ssl_context
    except Exception as e:
        print(f"[WARN] 创建SSL上下文失败: {e}")
        return None

def patch_urllib3():
    """修补urllib3以支持SSL证书验证绕过"""
    try:
        # 设置默认的SSL上下文
        ssl_context = create_ssl_context()
        if ssl_context:
            urllib3.util.ssl_.DEFAULT_CIPHERS = 'ALL:@SECLEVEL=1'
            urllib3.util.ssl_.create_urllib3_context = lambda: ssl_context
        return True
    except Exception as e:
        print(f"[WARN] urllib3修补失败: {e}")
        return False

def patch_requests():
    """修补requests库以支持SSL证书验证绕过"""
    try:
        # 创建自定义的Session类
        class CustomSession(requests.Session):
            def __init__(self):
                super().__init__()
                self.verify = False
                
            def request(self, method, url, **kwargs):
                kwargs['verify'] = False
                return super().request(method, url, **kwargs)
        
        # 替换默认的Session
        requests.Session = CustomSession
        return True
    except Exception as e:
        print(f"[WARN] requests修补失败: {e}")
        return False

def patch_whisper_download():
    """修补whisper模型下载的SSL问题"""
    try:
        import whisper
        
        # 保存原始的_download函数
        original_download = whisper._download
        
        def patched_download(url, download_root, in_memory=False):
            """修补后的下载函数"""
            try:
                # 使用requests进行下载，禁用SSL验证
                import requests
                from pathlib import Path
                
                # 创建下载目录
                download_root = Path(download_root)
                download_root.mkdir(parents=True, exist_ok=True)
                
                # 从URL中提取文件名
                filename = url.split('/')[-1]
                if '?' in filename:
                    filename = filename.split('?')[0]
                
                target_path = download_root / filename
                
                # 如果文件已存在且大小合理，跳过下载
                if target_path.exists() and target_path.stat().st_size > 1024*1024:
                    print(f"[OK] 模型文件已存在: {target_path}")
                    return str(target_path)
                
                print(f"🔽 开始下载模型: {filename}")
                
                # 设置请求头
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                # 使用requests下载，禁用SSL验证
                response = requests.get(url, headers=headers, stream=True, verify=False, timeout=300)
                response.raise_for_status()
                
                # 获取文件大小
                total_size = int(response.headers.get('content-length', 0))
                
                # 写入文件
                with open(target_path, 'wb') as f:
                    downloaded = 0
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            
                            # 显示下载进度
                            if total_size > 0:
                                percent = (downloaded / total_size) * 100
                                print(f"\r[DOWNLOAD] 下载进度: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='')
                
                print(f"\n[OK] 下载完成: {target_path}")
                return str(target_path)
                
            except Exception as e:
                print(f"[ERROR] 下载失败: {e}")
                # 如果修补的下载失败，回退到原始方法
                return original_download(url, download_root, in_memory)
        
        # 替换whisper的_download函数
        whisper._download = patched_download
        return True
        
    except Exception as e:
        print(f"[WARN] whisper下载修补失败: {e}")
        return False

def apply_ssl_fixes():
    """应用所有SSL修复"""
    print("[CONFIG] 应用SSL证书验证修复...")
    
    # 禁用SSL警告
    disable_ssl_warnings()
    
    # 修补urllib3
    if patch_urllib3():
        print("[OK] urllib3 SSL修补完成")
    else:
        print("[WARN] urllib3 SSL修补失败")
    
    # 修补requests
    if patch_requests():
        print("[OK] requests SSL修补完成")
    else:
        print("[WARN] requests SSL修补失败")
    
    # 修补whisper下载
    if patch_whisper_download():
        print("[OK] whisper下载SSL修补完成")
    else:
        print("[WARN] whisper下载SSL修补失败")
    
    print("[CONFIG] SSL证书验证修复应用完成")

def setup_ssl_for_platform():
    """根据平台设置SSL配置"""
    platform = sys.platform
    
    if platform == 'darwin':  # macOS
        print("[MACOS] 检测到macOS系统，应用macOS专用SSL配置...")
        # macOS可能需要特殊的证书处理
        os.environ['REQUESTS_CA_BUNDLE'] = '/System/Library/Frameworks/Security.framework/Versions/A/Resources/certificates'
        
    elif platform == 'win32':  # Windows
        print("🪟 检测到Windows系统，应用Windows专用SSL配置...")
        # Windows通常不需要特殊配置
        
    else:  # Linux或其他系统
        print("[LINUX] 检测到Linux系统，应用通用SSL配置...")
    
    # 应用通用SSL修复
    apply_ssl_fixes()

def create_ssl_config_file():
    """创建SSL配置文件"""
    config_content = """# SSL证书验证配置
# 此文件用于配置SSL证书验证行为

# 禁用SSL证书验证警告
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 设置requests默认不验证SSL
import requests
requests.packages.urllib3.disable_warnings()

# 设置环境变量
import os
os.environ['PYTHONHTTPSVERIFY'] = '0'
"""
    
    config_file = Path("ssl_config.py")
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print(f"[OK] SSL配置文件已创建: {config_file}")
        return True
    except Exception as e:
        print(f"[ERROR] 创建SSL配置文件失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] SSL证书验证修复工具")
    print("=" * 50)
    
    # 创建SSL配置文件
    create_ssl_config_file()
    
    # 根据平台设置SSL配置
    setup_ssl_for_platform()
    
    print("=" * 50)
    print("[OK] SSL证书验证修复完成！")
    print("[TIP] 现在可以正常使用whisper模型下载功能了")

if __name__ == "__main__":
    main() 