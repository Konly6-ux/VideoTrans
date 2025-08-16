#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import traceback
import argparse
import os

# [CONFIG] 应用SSL证书验证修复
def apply_ssl_fixes():
    """应用SSL证书验证修复"""
    try:
        import urllib3
        import warnings
        
        # 禁用SSL警告
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        warnings.filterwarnings('ignore', message='Unverified HTTPS request')
        
        # 设置环境变量
        os.environ['PYTHONHTTPSVERIFY'] = '0'
        
        # 修补requests库
        import requests
        class CustomSession(requests.Session):
            def __init__(self):
                super().__init__()
                self.verify = False
                
            def request(self, method, url, **kwargs):
                kwargs['verify'] = False
                return super().request(method, url, **kwargs)
        
        requests.Session = CustomSession
        
        print("[OK] SSL证书验证修复已应用", file=sys.stderr)
        return True
    except Exception as e:
        print(f"[WARN] SSL修复失败: {e}", file=sys.stderr)
        return False

# 在导入whisper之前应用SSL修复
apply_ssl_fixes()

import whisper

def load_whisper_model(model_name, device="cpu", download_root="models"):
    """强制优先使用本地模型，避免SSL下载问题"""
    model_path = os.path.join(download_root, f"{model_name}.pt")
    if os.path.exists(model_path):
        print(f"[worker] 强制使用本地模型: {model_path}", file=sys.stderr)
        # 直接加载本地模型文件，不进行SHA256校验
        return whisper.load_model(model_path, device=device)
    else:
        print(f"[worker] 本地模型不存在，尝试下载: {model_name}", file=sys.stderr)
        # 尝试下载模型，如果失败则使用默认行为
        try:
            return whisper.load_model(model_name, device=device, download_root=download_root)
        except Exception as download_error:
            print(f"[worker] 模型下载失败: {download_error}", file=sys.stderr)
            print(f"[worker] 尝试使用tiny模型作为备选", file=sys.stderr)
            return whisper.load_model('tiny', device=device, download_root=download_root)

def main():
    parser = argparse.ArgumentParser(description="Whisper命令行识别worker")
    parser.add_argument('--audio', required=True, help='音频文件路径')
    parser.add_argument('--model', default='tiny', help='模型名')
    parser.add_argument('--device', default='cpu', help='设备')
    parser.add_argument('--language', default=None, help='语言代码')
    parser.add_argument('--output', default=None, help='输出json文件路径')
    parser.add_argument('--prompt', default=None, help='初始提示')
    parser.add_argument('--word_timestamps', action='store_true', help='输出词级时间戳')
    parser.add_argument('--condition_on_previous_text', action='store_true', help='上下文条件')
    args = parser.parse_args()

    try:
        print(f"[worker] 加载模型: {args.model}", file=sys.stderr)
        
        # [CONFIG] 使用新的模型加载函数
        model = load_whisper_model(args.model, device=args.device, download_root="models")
        
        print(f"[worker] 模型加载成功", file=sys.stderr)
        print(f"[worker] 开始识别: {args.audio}", file=sys.stderr)
        
        result = model.transcribe(
            args.audio,
            language=args.language,
            word_timestamps=args.word_timestamps,
            initial_prompt=args.prompt,
            condition_on_previous_text=args.condition_on_previous_text
        )
        
        print(f"[worker] 识别完成", file=sys.stderr)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            
    except Exception as e:
        print(f"[worker] 识别异常: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(2)

if __name__ == "__main__":
    main() 