#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音内容验证和修复脚本
检查字幕识别、翻译和配音的完整性
"""

import os
import sys
import json
import time
import subprocess
from pathlib import Path
from typing import List, Dict, Optional

def analyze_subtitle_content(srt_file: str) -> Dict:
    """分析字幕文件内容"""
    print(f"[SEARCH] 分析字幕文件: {srt_file}")
    
    if not Path(srt_file).exists():
        return {"error": f"字幕文件不存在: {srt_file}"}
    
    try:
        with open(srt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 解析SRT格式
        lines = content.strip().split('\n')
        subtitles = []
        current_subtitle = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_subtitle:
                    subtitles.append(current_subtitle)
                    current_subtitle = {}
                continue
            
            if line.isdigit():
                if current_subtitle:
                    subtitles.append(current_subtitle)
                current_subtitle = {"index": int(line)}
            elif '-->' in line:
                time_parts = line.split(' --> ')
                if len(time_parts) == 2:
                    current_subtitle["start_time"] = time_parts[0]
                    current_subtitle["end_time"] = time_parts[1]
            else:
                if "text" not in current_subtitle:
                    current_subtitle["text"] = line
                else:
                    current_subtitle["text"] += " " + line
        
        if current_subtitle:
            subtitles.append(current_subtitle)
        
        # 分析结果
        total_duration = 0
        total_text_length = 0
        empty_subtitles = 0
        
        for sub in subtitles:
            if "start_time" in sub and "end_time" in sub:
                # 计算时长
                start_ms = time_to_ms(sub["start_time"])
                end_ms = time_to_ms(sub["end_time"])
                duration = end_ms - start_ms
                total_duration += duration
            
            if "text" in sub:
                text = sub["text"].strip()
                total_text_length += len(text)
                if not text:
                    empty_subtitles += 1
        
        return {
            "total_subtitles": len(subtitles),
            "total_duration_ms": total_duration,
            "total_duration_seconds": total_duration / 1000,
            "total_text_length": total_text_length,
            "empty_subtitles": empty_subtitles,
            "subtitles": subtitles,
            "content": content
        }
    
    except Exception as e:
        return {"error": f"解析字幕文件失败: {str(e)}"}

def time_to_ms(time_str: str) -> int:
    """将时间字符串转换为毫秒"""
    try:
        parts = time_str.replace(',', '.').split(':')
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
        return int((hours * 3600 + minutes * 60 + seconds) * 1000)
    except:
        return 0

def analyze_audio_file(audio_file: str) -> Dict:
    """分析音频文件"""
    print(f"[SEARCH] 分析音频文件: {audio_file}")
    
    if not Path(audio_file).exists():
        return {"error": f"音频文件不存在: {audio_file}"}
    
    try:
        # 使用ffprobe获取音频信息
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', '-show_streams', audio_file
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return {"error": f"ffprobe执行失败: {result.stderr}"}
        
        info = json.loads(result.stdout)
        
        # 提取音频信息
        format_info = info.get('format', {})
        audio_stream = None
        for stream in info.get('streams', []):
            if stream.get('codec_type') == 'audio':
                audio_stream = stream
                break
        
        duration = float(format_info.get('duration', 0))
        size = int(format_info.get('size', 0))
        
        return {
            "duration_seconds": duration,
            "duration_ms": int(duration * 1000),
            "size_bytes": size,
            "size_mb": size / (1024 * 1024),
            "format": format_info.get('format_name', ''),
            "codec": audio_stream.get('codec_name', '') if audio_stream else '',
            "sample_rate": audio_stream.get('sample_rate', '') if audio_stream else '',
            "channels": audio_stream.get('channels', '') if audio_stream else ''
        }
    
    except Exception as e:
        return {"error": f"分析音频文件失败: {str(e)}"}

def compare_subtitle_and_audio(subtitle_info: Dict, audio_info: Dict) -> Dict:
    """比较字幕和音频的匹配度"""
    print("[SEARCH] 比较字幕和音频匹配度...")
    
    if "error" in subtitle_info:
        return {"error": subtitle_info["error"]}
    
    if "error" in audio_info:
        return {"error": audio_info["error"]}
    
    subtitle_duration = subtitle_info.get("total_duration_ms", 0)
    audio_duration = audio_info.get("duration_ms", 0)
    
    duration_diff = abs(subtitle_duration - audio_duration)
    duration_ratio = min(subtitle_duration, audio_duration) / max(subtitle_duration, audio_duration) if max(subtitle_duration, audio_duration) > 0 else 0
    
    # 计算覆盖率
    coverage = min(subtitle_duration, audio_duration) / max(subtitle_duration, audio_duration) if max(subtitle_duration, audio_duration) > 0 else 0
    
    return {
        "subtitle_duration_ms": subtitle_duration,
        "audio_duration_ms": audio_duration,
        "duration_difference_ms": duration_diff,
        "duration_ratio": duration_ratio,
        "coverage_percentage": coverage * 100,
        "is_matched": coverage > 0.8,  # 80%以上认为匹配
        "subtitle_seconds": subtitle_duration / 1000,
        "audio_seconds": audio_duration / 1000
    }

def check_tts_output_files(cache_dir: str) -> Dict:
    """检查TTS输出文件"""
    print(f"[SEARCH] 检查TTS输出文件: {cache_dir}")
    
    cache_path = Path(cache_dir)
    if not cache_path.exists():
        return {"error": f"缓存目录不存在: {cache_dir}"}
    
    # 查找TTS相关文件
    tts_files = []
    concat_file = None
    
    for file in cache_path.rglob("*"):
        if file.is_file():
            if "tts" in file.name.lower() or file.suffix in ['.wav', '.mp3', '.m4a']:
                tts_files.append(str(file))
            elif "concat" in file.name.lower() and file.suffix == '.txt':
                concat_file = str(file)
    
    # 分析concat文件
    concat_info = None
    if concat_file and Path(concat_file).exists():
        try:
            with open(concat_file, 'r', encoding='utf-8') as f:
                concat_content = f.read()
            concat_lines = concat_content.strip().split('\n')
            concat_info = {
                "file": concat_file,
                "total_files": len([line for line in concat_lines if line.startswith('file')]),
                "content": concat_content
            }
        except Exception as e:
            concat_info = {"error": str(e)}
    
    return {
        "tts_files": tts_files,
        "concat_file": concat_info,
        "total_tts_files": len(tts_files)
    }

def verify_dubbing_process(video_path: str, output_dir: str) -> Dict:
    """验证配音处理过程"""
    print(f"[SEARCH] 验证配音处理过程...")
    
    video_path = Path(video_path)
    output_path = Path(output_dir)
    
    if not video_path.exists():
        return {"error": f"视频文件不存在: {video_path}"}
    
    if not output_path.exists():
        return {"error": f"输出目录不存在: {output_path}"}
    
    # 查找相关文件
    source_srt = None
    target_srt = None
    target_audio = None
    output_video = None
    cache_dir = None
    
    # 查找字幕文件
    for srt_file in output_path.glob("*.srt"):
        if "zh-cn" in srt_file.name or "source" in srt_file.name:
            source_srt = str(srt_file)
        elif "en" in srt_file.name or "target" in srt_file.name:
            target_srt = str(srt_file)
    
    # 查找音频文件
    for audio_file in output_path.glob("*.m4a"):
        if "en" in audio_file.name or "target" in audio_file.name:
            target_audio = str(audio_file)
    
    # 查找输出视频
    for video_file in output_path.glob("*.mp4"):
        if video_file.name != video_path.name:
            output_video = str(video_file)
    
    # 查找缓存目录
    for subdir in output_path.iterdir():
        if subdir.is_dir() and "cache" in subdir.name:
            cache_dir = str(subdir)
            break
    
    # 分析各个文件
    results = {
        "video_path": str(video_path),
        "output_dir": str(output_path),
        "source_srt": source_srt,
        "target_srt": target_srt,
        "target_audio": target_audio,
        "output_video": output_video,
        "cache_dir": cache_dir
    }
    
    # 分析字幕文件
    if source_srt:
        results["source_subtitle"] = analyze_subtitle_content(source_srt)
    
    if target_srt:
        results["target_subtitle"] = analyze_subtitle_content(target_srt)
    
    # 分析音频文件
    if target_audio:
        results["target_audio_info"] = analyze_audio_file(target_audio)
    
    # 分析输出视频
    if output_video:
        results["output_video_info"] = analyze_audio_file(output_video)
    
    # 检查TTS输出
    if cache_dir:
        results["tts_output"] = check_tts_output_files(cache_dir)
    
    # 比较匹配度
    if "target_subtitle" in results and "target_audio_info" in results:
        results["matching_analysis"] = compare_subtitle_and_audio(
            results["target_subtitle"], 
            results["target_audio_info"]
        )
    
    return results

def generate_verification_report(results: Dict) -> str:
    """生成验证报告"""
    print("[STATS] 生成验证报告...")
    
    report = []
    report.append("=" * 60)
    report.append("[CINEMA] 配音内容验证报告")
    report.append("=" * 60)
    
    # 基本信息
    report.append(f"📹 视频文件: {results.get('video_path', 'N/A')}")
    report.append(f"📁 输出目录: {results.get('output_dir', 'N/A')}")
    report.append("")
    
    # 文件存在性检查
    report.append("📋 文件存在性检查:")
    files_to_check = [
        ("源字幕文件", results.get('source_srt')),
        ("目标字幕文件", results.get('target_srt')),
        ("目标音频文件", results.get('target_audio')),
        ("输出视频文件", results.get('output_video')),
        ("缓存目录", results.get('cache_dir'))
    ]
    
    for name, path in files_to_check:
        if path and Path(path).exists():
            report.append(f"   [OK] {name}: {path}")
        else:
            report.append(f"   [ERROR] {name}: {path or 'N/A'}")
    
    report.append("")
    
    # 字幕分析
    if "source_subtitle" in results and "error" not in results["source_subtitle"]:
        sub = results["source_subtitle"]
        report.append("[NOTE] 源字幕分析:")
        report.append(f"   总字幕数: {sub.get('total_subtitles', 0)}")
        report.append(f"   总时长: {sub.get('total_duration_seconds', 0):.2f}秒")
        report.append(f"   总文本长度: {sub.get('total_text_length', 0)}字符")
        report.append(f"   空字幕数: {sub.get('empty_subtitles', 0)}")
        report.append("")
    
    if "target_subtitle" in results and "error" not in results["target_subtitle"]:
        sub = results["target_subtitle"]
        report.append("[NOTE] 目标字幕分析:")
        report.append(f"   总字幕数: {sub.get('total_subtitles', 0)}")
        report.append(f"   总时长: {sub.get('total_duration_seconds', 0):.2f}秒")
        report.append(f"   总文本长度: {sub.get('total_text_length', 0)}字符")
        report.append(f"   空字幕数: {sub.get('empty_subtitles', 0)}")
        report.append("")
    
    # 音频分析
    if "target_audio_info" in results and "error" not in results["target_audio_info"]:
        audio = results["target_audio_info"]
        report.append("[MELODY] 目标音频分析:")
        report.append(f"   时长: {audio.get('duration_seconds', 0):.2f}秒")
        report.append(f"   大小: {audio.get('size_mb', 0):.2f}MB")
        report.append(f"   格式: {audio.get('format', 'N/A')}")
        report.append(f"   编码: {audio.get('codec', 'N/A')}")
        report.append("")
    
    # 匹配度分析
    if "matching_analysis" in results and "error" not in results["matching_analysis"]:
        match = results["matching_analysis"]
        report.append("[SEARCH] 匹配度分析:")
        report.append(f"   字幕时长: {match.get('subtitle_seconds', 0):.2f}秒")
        report.append(f"   音频时长: {match.get('audio_seconds', 0):.2f}秒")
        report.append(f"   时长差异: {match.get('duration_difference_ms', 0)}毫秒")
        report.append(f"   覆盖率: {match.get('coverage_percentage', 0):.1f}%")
        
        if match.get('is_matched', False):
            report.append("   [OK] 字幕和音频匹配良好")
        else:
            report.append("   [ERROR] 字幕和音频不匹配")
        report.append("")
    
    # TTS输出分析
    if "tts_output" in results and "error" not in results["tts_output"]:
        tts = results["tts_output"]
        report.append("[SOUND] TTS输出分析:")
        report.append(f"   TTS文件数: {tts.get('total_tts_files', 0)}")
        if tts.get('concat_file'):
            concat = tts['concat_file']
            if "error" not in concat:
                report.append(f"   合并文件数: {concat.get('total_files', 0)}")
            else:
                report.append(f"   合并文件错误: {concat.get('error', 'N/A')}")
        report.append("")
    
    # 问题诊断
    report.append("[CONFIG] 问题诊断:")
    
    issues = []
    
    # 检查文件缺失
    if not results.get('source_srt') or not Path(results.get('source_srt', '')).exists():
        issues.append("源字幕文件缺失")
    
    if not results.get('target_srt') or not Path(results.get('target_srt', '')).exists():
        issues.append("目标字幕文件缺失")
    
    if not results.get('target_audio') or not Path(results.get('target_audio', '')).exists():
        issues.append("目标音频文件缺失")
    
    if not results.get('output_video') or not Path(results.get('output_video', '')).exists():
        issues.append("输出视频文件缺失")
    
    # 检查时长匹配
    if "matching_analysis" in results and "error" not in results["matching_analysis"]:
        match = results["matching_analysis"]
        if not match.get('is_matched', False):
            issues.append(f"字幕和音频不匹配 (覆盖率: {match.get('coverage_percentage', 0):.1f}%)")
    
    # 检查TTS输出
    if "tts_output" in results and "error" not in results["tts_output"]:
        tts = results["tts_output"]
        if tts.get('total_tts_files', 0) == 0:
            issues.append("TTS输出文件缺失")
    
    if issues:
        for issue in issues:
            report.append(f"   [ERROR] {issue}")
    else:
        report.append("   [OK] 未发现明显问题")
    
    report.append("")
    report.append("=" * 60)
    
    return "\n".join(report)

def main():
    """主函数"""
    print("[START] 配音内容验证脚本启动")
    
    # 检查命令行参数
    if len(sys.argv) < 2:
        print("用法: python dubbing_content_verification.py <视频文件路径> [输出目录路径]")
        print("示例: python dubbing_content_verification.py /path/to/video.mp4 /path/to/output")
        return
    
    video_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    # 如果只提供了视频路径，尝试推断输出目录
    if not output_dir:
        video_path_obj = Path(video_path)
        # 尝试在视频同目录下查找输出文件夹
        video_dir = video_path_obj.parent
        possible_outputs = []
        
        for item in video_dir.iterdir():
            if item.is_dir() and item.name != video_path_obj.stem:
                possible_outputs.append(str(item))
        
        if possible_outputs:
            output_dir = possible_outputs[0]
            print(f"[SEARCH] 自动检测到输出目录: {output_dir}")
        else:
            print("[ERROR] 未找到输出目录，请手动指定")
            return
    
    # 执行验证
    results = verify_dubbing_process(video_path, output_dir)
    
    # 生成报告
    report = generate_verification_report(results)
    
    # 保存报告
    report_file = f"dubbing_verification_report_{int(time.time())}.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(report)
    print(f"📄 详细报告已保存到: {report_file}")
    
    # 返回结果
    if "error" in results:
        print(f"[ERROR] 验证失败: {results['error']}")
        return False
    
    # 检查是否有严重问题
    has_issues = False
    if "matching_analysis" in results and "error" not in results["matching_analysis"]:
        if not results["matching_analysis"].get('is_matched', False):
            has_issues = True
    
    if has_issues:
        print("[WARN] 发现配音内容问题，建议检查处理流程")
        return False
    else:
        print("[OK] 配音内容验证通过")
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 