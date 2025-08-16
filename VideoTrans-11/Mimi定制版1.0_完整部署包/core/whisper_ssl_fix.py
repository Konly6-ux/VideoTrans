#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Whisper SSL彻底修复模块
解决large-v3模型下载的SSL证书验证问题
"""

import os
import sys
import ssl
import urllib3
import warnings
import urllib.request
import urllib.error
from pathlib import Path

def apply_whisper_ssl_fix():
    """应用whisper SSL修复"""
    print("[CONFIG] 应用Whisper SSL修复...")
    
    # 禁用SSL警告
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    warnings.filterwarnings('ignore', message='Unverified HTTPS request')
    
    # 设置环境变量
    os.environ['PYTHONHTTPSVERIFY'] = '0'
    os.environ['CURL_CA_BUNDLE'] = ''
    os.environ['REQUESTS_CA_BUNDLE'] = ''
    
    # 创建SSL上下文
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    # 修补urllib.request
    import http.client
    
    class CustomHTTPHandler(urllib.request.HTTPHandler):
        def http_open(self, req):
            return self.do_open(http.client.HTTPConnection, req)
    
    class CustomHTTPSHandler(urllib.request.HTTPSHandler):
        def https_open(self, req):
            return self.do_open(http.client.HTTPSConnection, req, context=ssl_context)
    
    # 安装自定义处理器
    opener = urllib.request.build_opener(CustomHTTPHandler(), CustomHTTPSHandler())
    urllib.request.install_opener(opener)
    
    print("[OK] Whisper SSL修复已应用")

def force_load_local_model(model_name, download_root="models"):
    """强制加载本地模型，避免下载"""
    model_path = Path(download_root) / f"{model_name}.pt"
    
    if model_path.exists():
        print(f"📁 发现本地模型: {model_path}")
        return str(model_path)
    else:
        print(f"[WARN] 本地模型不存在: {model_path}")
        return None

def patch_whisper_download():
    """修补whisper下载函数"""
    try:
        import whisper
        original_download = whisper._download
        
        def patched_download(url, download_root, in_memory=False):
            """修补的下载函数"""
            try:
                # 尝试使用原始下载
                return original_download(url, download_root, in_memory)
            except (urllib.error.URLError, ssl.SSLCertVerificationError) as e:
                print(f"[WARN] SSL下载失败，尝试强制下载: {e}")
                
                # 强制下载，忽略SSL验证
                import requests
                from pathlib import Path
                
                # 创建下载目录
                download_root_path = Path(download_root)
                download_root_path.mkdir(parents=True, exist_ok=True)
                
                # 从URL中提取文件名
                filename = url.split('/')[-1]
                if '?' in filename:
                    filename = filename.split('?')[0]
                
                target_path = download_root_path / filename
                
                # 使用requests强制下载
                session = requests.Session()
                session.verify = False
                
                response = session.get(url, stream=True, timeout=300)
                response.raise_for_status()
                
                with open(target_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                print(f"[OK] 强制下载完成: {target_path}")
                return target_path
        
        # 替换原始下载函数
        whisper._download = patched_download
        print("[OK] Whisper下载函数已修补")
        
    except Exception as e:
        print(f"[WARN] 修补whisper下载函数失败: {e}")

def setup_whisper_environment():
    """设置whisper环境"""
    print("[CONFIG] 设置Whisper环境...")
    
    # 应用SSL修复
    apply_whisper_ssl_fix()
    
    # 修补下载函数
    patch_whisper_download()
    
    # 设置模型目录
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    print("[OK] Whisper环境设置完成")

if __name__ == "__main__":
    setup_whisper_environment()
    
    # 测试large-v3模型
    try:
        import whisper
        print("🧪 测试large-v3模型加载...")
        model = whisper.load_model('large-v3')
        print("[OK] large-v3模型加载成功！")
    except Exception as e:
        print(f"[ERROR] large-v3模型加载失败: {e}") 