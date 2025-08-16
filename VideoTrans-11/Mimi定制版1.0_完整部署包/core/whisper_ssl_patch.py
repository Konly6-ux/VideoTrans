#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Whisper SSL补丁模块
修复whisper模型下载时的SSL证书验证问题
"""

import os
import sys
import urllib3
import warnings
import requests
from pathlib import Path

def apply_whisper_ssl_patch():
    """应用whisper SSL补丁"""
    try:
        # 禁用SSL警告
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        warnings.filterwarnings('ignore', message='Unverified HTTPS request')
        
        # 设置环境变量
        os.environ['PYTHONHTTPSVERIFY'] = '0'
        
        # 修补requests库
        class CustomSession(requests.Session):
            def __init__(self):
                super().__init__()
                self.verify = False
                
            def request(self, method, url, **kwargs):
                kwargs['verify'] = False
                return super().request(method, url, **kwargs)
        
        requests.Session = CustomSession
        
        # 修补whisper下载函数
        try:
            import whisper
            
            # 保存原始的_download函数
            original_download = whisper._download
            
            def patched_download(url, download_root, in_memory=False):
                """修补后的下载函数"""
                try:
                    # 使用requests进行下载，禁用SSL验证
                    from pathlib import Path
                    
                    # 创建下载目录
                    download_root_path = Path(download_root)
                    download_root_path.mkdir(parents=True, exist_ok=True)
                    
                    # 从URL中提取文件名
                    filename = url.split('/')[-1]
                    if '?' in filename:
                        filename = filename.split('?')[0]
                    
                    target_path = download_root_path / filename
                    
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
            print("[OK] Whisper下载SSL补丁已应用")
            
        except ImportError:
            print("[WARN] Whisper模块未安装，跳过SSL补丁")
        except Exception as e:
            print(f"[WARN] Whisper SSL补丁应用失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Whisper SSL补丁应用失败: {e}")
        return False

def setup_whisper_environment():
    """设置whisper环境"""
    try:
        # 设置环境变量
        os.environ['PYTHONHTTPSVERIFY'] = '0'
        os.environ['PYTHONWARNINGS'] = 'ignore'
        
        # 创建models目录
        models_dir = Path("models")
        models_dir.mkdir(exist_ok=True)
        
        print("[OK] Whisper环境设置完成")
        return True
    except Exception as e:
        print(f"[ERROR] Whisper环境设置失败: {e}")
        return False

def main():
    """主函数"""
    print("[CONFIG] 应用Whisper SSL补丁...")
    
    # 设置环境
    setup_whisper_environment()
    
    # 应用SSL补丁
    if apply_whisper_ssl_patch():
        print("[OK] Whisper SSL补丁应用成功")
    else:
        print("[ERROR] Whisper SSL补丁应用失败")

if __name__ == "__main__":
    main()
