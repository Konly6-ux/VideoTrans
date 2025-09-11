#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
后端试验：构造包含 TTS + 间隔音 + 背景音 的样例音频与字幕，
使用当前实现的“最终片段时间线重建 + 合成后微校准”逻辑生成唯一 SRT，
验证与最终媒体严格对齐。
"""

import os
import sys
import json
import shutil
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from videotrans.configure import config
from videotrans.task._rate import PreciseSpeedRate


def run_cmd(cmd):
    import subprocess
    # 二进制捕获，避免控制台编码差异引发解码错误
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def ms(ms):
    return int(ms)


def main():
    out_dir = project_root / 'test_output' / 'alignment_sandbox'
    out_dir.mkdir(parents=True, exist_ok=True)

    # 试验参数：TTS 段、间隔、背景
    # 三个 TTS 段：1500ms, 3000ms, 2200ms；中间穿插 400ms 间隔；
    # 在第二个与第三个之间插入 3500ms 背景区（>2s）。
    segments_spec = [
        {"type": "tts_audio", "dur": 1500, "text": "第一句内容"},
        {"type": "interval_audio", "dur": 400, "text": ""},
        {"type": "tts_audio", "dur": 3000, "text": "第二句内容"},
        {"type": "background_audio", "dur": 3500, "text": "[音乐]"},
        {"type": "tts_audio", "dur": 2200, "text": "第三句内容"},
    ]

    # 生成各段音频
    audio_parts = []
    cur_ms = 0
    for idx, spec in enumerate(segments_spec):
        t = spec["type"]
        d = spec["dur"]/1000.0
        out = out_dir / f"seg_{idx:02d}_{t}.m4a"
        if t == 'tts_audio':
            # 用正弦波模拟 TTS（220Hz）
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi', '-i', f'sine=frequency=220:duration={d}',
                '-c:a', 'aac', '-b:a', '128k', str(out)
            ]
        elif t == 'interval_audio':
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi', '-i', f'anullsrc=duration={d}',
                '-c:a', 'aac', '-b:a', '128k', str(out)
            ]
        else:  # background_audio
            # 用粉噪模拟背景
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi', '-i', f'anoisesrc=color=pink:duration={d}',
                '-c:a', 'aac', '-b:a', '128k', str(out)
            ]
        r = run_cmd(cmd)
        if r.returncode != 0:
            print('生成片段失败:', r.stderr)
            return 1
        audio_parts.append(str(out))

    # 合并成总音频
    filter_inputs = []
    filter_labels = []
    cmd = [config.FFMPEG_BIN, '-y']
    for i, p in enumerate(audio_parts):
        cmd += ['-i', p]
        filter_labels.append(f'[{i}:a]')
    filter_complex = ''.join(filter_labels) + f'concat=n={len(audio_parts)}:v=0:a=1[out]'
    target_audio = out_dir / 'sandbox_audio.m4a'
    cmd += ['-filter_complex', filter_complex, '-map', '[out]', '-c:a', 'aac', '-b:a', '192k', str(target_audio)]
    r = run_cmd(cmd)
    if r.returncode != 0:
        print('合并音频失败:', r.stderr)
        return 1

    # 构造原字幕（基于原设定时间线）
    srt = []
    idx = 1
    cur = 0
    def ms_to_srt(msv:int):
        msv = max(0, int(msv))
        h = msv // 3600000
        msv %= 3600000
        m = msv // 60000
        msv %= 60000
        s = msv // 1000
        msr = msv % 1000
        return f"{h:02d}:{m:02d}:{s:02d},{msr:03d}"

    for spec in segments_spec:
        start = cur
        end = cur + spec['dur']
        if spec['type'] == 'tts_audio':
            srt.append(str(idx))
            srt.append(f"{ms_to_srt(start)} --> {ms_to_srt(end)}")
            srt.append(spec['text'])
            srt.append("")
            idx += 1
        cur = end
    original_srt = out_dir / 'original.srt'
    original_srt.write_text('\n'.join(srt).strip(), encoding='utf-8')

    # 构造最终片段时间线（与生成音频一致）供重建 SRT
    cur = 0
    audio_segments = []
    for spec in segments_spec:
        start = cur
        end = cur + spec['dur']
        item = {
            'start_time_ms': start,
            'end_time_ms': end,
            'duration_ms': spec['dur'],
            'segment_type': spec['type'],
            'text': spec['text']
        }
        audio_segments.append(item)
        cur = end

    # 生成一个等长的纯色测试视频，便于做微校准
    total_sec = cur/1000.0
    target_video = out_dir / 'sandbox_video.mp4'
    r = run_cmd([config.FFMPEG_BIN, '-y', '-f', 'lavfi', '-i', f'color=black:size=1280x720:rate=30:duration={total_sec}',
                 '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-an', str(target_video)])
    if r.returncode != 0:
        print('生成测试视频失败:', r.stderr)
        return 1

    # 使用当前实现重建并校准 SRT（唯一字幕）
    target_srt = out_dir / 'ja.srt'
    rate = PreciseSpeedRate([], 'sandbox', cache_folder=str(out_dir))
    ok1 = rate._build_srt_from_final_segments(audio_segments, str(target_srt))
    ok2 = rate._calibrate_subtitle_to_video(str(target_srt), str(target_video))

    # 输出结果摘要
    print(json.dumps({
        'audio': str(target_audio),
        'video': str(target_video),
        'original_srt': str(original_srt),
        'aligned_srt': str(target_srt),
        'build_ok': ok1,
        'calibrate_ok': ok2
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    raise SystemExit(main())


