#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import traceback
import argparse
import whisper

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
        model = whisper.load_model(args.model, device=args.device, download_root="models")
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