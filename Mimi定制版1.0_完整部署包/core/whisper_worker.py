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

# [CONFIG] 设置ffmpeg路径
def setup_ffmpeg_path():
    """设置ffmpeg路径"""
    import os
    import subprocess
    
    # 检查ffmpeg是否在PATH中
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        print("[OK] ffmpeg已在PATH中", file=sys.stderr)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    # 尝试设置ffmpeg路径
    possible_paths = [
        "ffmpeg/ffmpeg.exe",
        "ffmpeg/bin/ffmpeg.exe",
        "ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
        "ffmpeg-master-latest-win64-gpl/ffmpeg.exe",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            os.environ['PATH'] = os.path.dirname(os.path.abspath(path)) + os.pathsep + os.environ.get('PATH', '')
            print(f"[OK] 已设置ffmpeg路径: {os.path.abspath(path)}", file=sys.stderr)
            return True
    
    print("[WARN] 未找到ffmpeg，可能影响音频处理", file=sys.stderr)
    return False

# 设置ffmpeg路径
setup_ffmpeg_path()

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

    # [HOT] 【紧急修复】- 立即开始处理
    print(f"[worker] [HOT] 紧急模式：立即开始处理", file=sys.stderr)
    print(f"[worker] 音频文件: {args.audio}", file=sys.stderr)
    print(f"[worker] 模型: {args.model}", file=sys.stderr)
    print(f"[worker] 设备: {args.device}", file=sys.stderr)

    try:
        print(f"[worker] 加载模型: {args.model}", file=sys.stderr)
        print(f"[worker] 使用设备: {args.device}", file=sys.stderr)
        
        # [HOT] 【性能优化】- 使用新的模型加载函数
        model = load_whisper_model(args.model, device=args.device, download_root="models")
        
        print(f"[worker] 模型加载成功", file=sys.stderr)
        
        # [CONFIG] 检查音频文件是否存在
        if not os.path.exists(args.audio):
            print(f"[worker] 错误: 音频文件不存在: {args.audio}", file=sys.stderr)
            sys.exit(1)
        
        print(f"[worker] 开始识别: {args.audio}", file=sys.stderr)
        print(f"[worker] 文件大小: {os.path.getsize(args.audio)} bytes", file=sys.stderr)
        
        # [HOT] 【性能优化】- 添加进度输出
        import time
        start_time = time.time()
        
        try:
            # [HOT] 【性能优化】- 设置更好的参数
            transcribe_kwargs = {
                'language': args.language,
                'word_timestamps': args.word_timestamps,
                'initial_prompt': args.prompt,
                'condition_on_previous_text': args.condition_on_previous_text
            }
            
            # 移除None值
            transcribe_kwargs = {k: v for k, v in transcribe_kwargs.items() if v is not None}
            
            print(f"[worker] 开始transcribe调用...", file=sys.stderr)
            result = model.transcribe(args.audio, **transcribe_kwargs)
            
            end_time = time.time()
            print(f"[worker] 识别完成，耗时: {end_time - start_time:.2f}秒", file=sys.stderr)
            
        except Exception as e:
            print(f"[worker] 识别异常: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc()
            sys.exit(2)
        
        print(f"[worker] 识别完成，结果片段数: {len(result.get('segments', []))}", file=sys.stderr)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"[worker] 结果已保存到: {args.output}", file=sys.stderr)
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            
    except Exception as e:
        print(f"[worker] 识别异常: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(2)

if __name__ == "__main__":
    main() 