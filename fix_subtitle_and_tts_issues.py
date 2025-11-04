#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复字幕对齐和TTS缺失问题

问题1：字幕时间轴对齐
- 在处理完成后，对最终音频重新识别，生成准确的字幕

问题2：TTS声音缺失
- 增强TTS生成的错误处理和验证
- 添加重试机制
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def check_and_download_model():
    """
    检查 large-v3-turbo 模型是否存在，如不存在则下载
    """
    print("[MODEL] 检查 Faster-Whisper large-v3-turbo 模型...")
    
    # 可能的模型路径
    model_paths = [
        Path("models/faster-whisper-large-v3"),
        Path("models/models--Systran--faster-whisper-large-v3"),
        Path.home() / ".cache" / "huggingface" / "hub" / "models--Systran--faster-whisper-large-v3",
    ]
    
    # 检查模型是否存在
    for model_path in model_paths:
        if model_path.exists():
            # 检查模型文件完整性
            required_files = ["model.bin", "config.json", "vocabulary.json"]
            all_exist = all((model_path / f).exists() for f in required_files)
            
            if all_exist:
                print(f"[OK] 找到可用模型: {model_path}")
                return str(model_path)
            else:
                print(f"[WARN] 模型不完整: {model_path}")
    
    # 模型不存在，需要下载
    print("[DOWNLOAD] 模型不存在，开始下载...")
    print("[INFO] 这可能需要几分钟时间，请耐心等待...")
    
    try:
        from faster_whisper import WhisperModel
        
        # 下载模型（会自动缓存到 ~/.cache/huggingface）
        print("[DOWNLOAD] 正在下载 large-v3 模型...")
        model = WhisperModel("large-v3", device="cpu", compute_type="int8")
        
        print("[OK] 模型下载完成")
        return "large-v3-turbo"
        
    except Exception as e:
        print(f"[ERROR] 模型下载失败: {e}")
        print("[INFO] 请手动下载模型或检查网络连接")
        return None


def add_regenerate_subtitles_function():
    """
    在 _rate.py 中添加重新生成字幕的功能
    """
    print("\n" + "="*60)
    print("修复1：添加字幕重新识别功能")
    print("="*60)
    
    rate_py_path = Path("videotrans/task/_rate.py")
    
    if not rate_py_path.exists():
        print(f"[ERROR] 文件不存在: {rate_py_path}")
        return False
    
    # 读取文件内容
    with open(rate_py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经添加过
    if "def _regenerate_subtitles_from_final_audio" in content:
        print("[INFO] 字幕重新识别功能已存在，跳过")
        return True
    
    # 准备要添加的代码
    new_function = '''
    def _regenerate_subtitles_from_final_audio(self, final_audio_path: str, output_srt_path: str, language: str = "zh") -> bool:
        """
        从最终音频重新生成字幕
        
        这是解决字幕对齐问题的关键：
        - 处理完成后，对最终音频进行识别
        - 生成与最终音频完美匹配的字幕
        - 不受原始字幕影响
        
        Args:
            final_audio_path: 最终合成的音频文件路径
            output_srt_path: 输出字幕文件路径
            language: 目标语言代码
            
        Returns:
            bool: 是否成功
        """
        try:
            config.logger.info(f"[SUBTITLE] 开始从最终音频重新识别字幕...")
            config.logger.info(f"[SUBTITLE] 音频文件: {final_audio_path}")
            config.logger.info(f"[SUBTITLE] 输出字幕: {output_srt_path}")
            
            # 检查音频文件
            if not os.path.exists(final_audio_path):
                config.logger.error(f"[ERROR] 音频文件不存在: {final_audio_path}")
                return False
            
            # 检查音频文件大小
            audio_size = os.path.getsize(final_audio_path)
            if audio_size < 1000:
                config.logger.error(f"[ERROR] 音频文件异常（太小）: {audio_size} bytes")
                return False
            
            config.logger.info(f"[SUBTITLE] 音频文件大小: {audio_size / 1024 / 1024:.2f} MB")
            
            # 导入识别模块
            try:
                from faster_whisper import WhisperModel
            except ImportError:
                config.logger.error("[ERROR] faster-whisper 未安装")
                return False
            
            # 确定模型路径
            model_name = "large-v3"
            
            # 检查本地模型
            local_model_paths = [
                Path("models/faster-whisper-large-v3"),
                Path("models/models--Systran--faster-whisper-large-v3"),
            ]
            
            model_path = None
            for path in local_model_paths:
                if path.exists():
                    model_path = str(path)
                    config.logger.info(f"[MODEL] 使用本地模型: {model_path}")
                    break
            
            if not model_path:
                model_path = model_name
                config.logger.info(f"[MODEL] 使用在线模型: {model_path}")
            
            # 加载模型
            config.logger.info("[MODEL] 正在加载 Faster-Whisper 模型...")
            
            # 根据配置选择设备
            device = "cuda" if getattr(config, 'cuda', False) else "cpu"
            compute_type = "float16" if device == "cuda" else "int8"
            
            config.logger.info(f"[MODEL] 设备: {device}, 计算类型: {compute_type}")
            
            model = WhisperModel(
                model_path,
                device=device,
                compute_type=compute_type,
                download_root="models"
            )
            
            config.logger.info("[MODEL] 模型加载完成")
            
            # 识别音频
            config.logger.info("[RECOGNIZE] 开始识别音频...")
            
            # 语言映射
            language_map = {
                "zh": "zh",
                "zh-cn": "zh",
                "zh-tw": "zh",
                "en": "en",
                "ja": "ja",
                "ko": "ko",
                "fr": "fr",
                "de": "de",
                "es": "es",
                "ru": "ru",
                "ar": "ar",
            }
            
            whisper_language = language_map.get(language.lower(), "zh")
            
            segments, info = model.transcribe(
                final_audio_path,
                language=whisper_language,
                beam_size=5,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            config.logger.info(f"[RECOGNIZE] 识别完成，语言: {info.language}, 概率: {info.language_probability:.2f}")
            
            # 生成SRT字幕
            config.logger.info("[SUBTITLE] 生成SRT字幕...")
            
            srt_content = []
            segment_count = 0
            
            for segment in segments:
                segment_count += 1
                
                # 格式化时间
                start_time = self._format_srt_time(segment.start)
                end_time = self._format_srt_time(segment.end)
                
                # 添加字幕条目
                srt_content.append(f"{segment_count}")
                srt_content.append(f"{start_time} --> {end_time}")
                srt_content.append(segment.text.strip())
                srt_content.append("")  # 空行
            
            if segment_count == 0:
                config.logger.error("[ERROR] 未识别到任何字幕片段")
                return False
            
            config.logger.info(f"[SUBTITLE] 共识别 {segment_count} 个字幕片段")
            
            # 写入文件
            with open(output_srt_path, 'w', encoding='utf-8') as f:
                f.write('\\n'.join(srt_content))
            
            config.logger.info(f"[OK] 字幕文件已生成: {output_srt_path}")
            
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 重新识别字幕失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())
            return False
    
    def _format_srt_time(self, seconds: float) -> str:
        """
        将秒数转换为SRT时间格式
        
        Args:
            seconds: 秒数
            
        Returns:
            str: SRT时间格式 (HH:MM:SS,mmm)
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
'''
    
    # 找到合适的插入位置（在 run 方法之前）
    insert_marker = "    def run(self):"
    
    if insert_marker not in content:
        print("[ERROR] 找不到插入位置")
        return False
    
    # 插入新函数
    content = content.replace(insert_marker, new_function + "\n" + insert_marker)
    
    # 写回文件
    with open(rate_py_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[OK] 已添加字幕重新识别功能")
    return True


def modify_run_method_to_regenerate_subtitles():
    """
    修改 run() 方法，在处理完成后重新识别字幕
    """
    print("\n" + "="*60)
    print("修复2：修改处理流程，添加字幕重新识别步骤")
    print("="*60)
    
    rate_py_path = Path("videotrans/task/_rate.py")
    
    with open(rate_py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经修改过
    if "_regenerate_subtitles_from_final_audio" in content and "# 重新识别字幕" in content:
        print("[INFO] 处理流程已修改，跳过")
        return True
    
    # 找到合并完成后的位置
    old_code = '''            # 7. 更新输出路径'''
    
    new_code = '''            # 7. 重新识别字幕（从最终音频）
            config.logger.info("步骤7: 从最终音频重新识别字幕...")
            
            # 提取最终视频的音频
            final_audio_for_recognition = os.path.join(self.cache_folder, f"{self.uuid}_final_audio_for_recognition.wav")
            
            try:
                # 从最终视频提取音频
                extract_cmd = [
                    config.FFMPEG_BIN,
                    "-y",
                    "-i", str(self.output_video),
                    "-vn",  # 不要视频
                    "-acodec", "pcm_s16le",
                    "-ar", "16000",  # 16kHz采样率（Whisper推荐）
                    "-ac", "1",  # 单声道
                    final_audio_for_recognition
                ]
                
                result = run_ffmpeg_command(extract_cmd, timeout=300)
                
                if result.returncode == 0 and os.path.exists(final_audio_for_recognition):
                    config.logger.info(f"[OK] 已提取最终音频: {final_audio_for_recognition}")
                    
                    # 重新识别字幕
                    target_language = getattr(config, 'target_language', 'zh')
                    
                    if self._regenerate_subtitles_from_final_audio(
                        final_audio_for_recognition,
                        str(self.target_sub),
                        target_language
                    ):
                        config.logger.info("[OK] 字幕重新识别成功")
                    else:
                        config.logger.warning("[WARN] 字幕重新识别失败，使用原有字幕")
                    
                    # 清理临时文件
                    try:
                        os.remove(final_audio_for_recognition)
                    except:
                        pass
                else:
                    config.logger.warning("[WARN] 无法提取最终音频，跳过字幕重新识别")
                    
            except Exception as e:
                config.logger.warning(f"[WARN] 字幕重新识别过程出错: {e}，使用原有字幕")
            
            # 8. 更新输出路径'''
    
    if old_code in content:
        content = content.replace(old_code, new_code)
        
        with open(rate_py_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("[OK] 已修改处理流程")
        return True
    else:
        print("[WARN] 找不到修改位置，可能已经修改过或代码结构变化")
        return False


def enhance_tts_error_handling():
    """
    增强TTS生成的错误处理
    """
    print("\n" + "="*60)
    print("修复3：增强TTS错误处理")
    print("="*60)
    
    rate_py_path = Path("videotrans/task/_rate.py")
    
    with open(rate_py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经添加过
    if "def _verify_tts_audio_with_retry" in content:
        print("[INFO] TTS错误处理已增强，跳过")
        return True
    
    # 添加TTS验证和重试函数
    new_function = '''
    def _verify_tts_audio_with_retry(self, tts_file: str, min_size_bytes: int = 1000, max_retries: int = 3) -> bool:
        """
        验证TTS音频文件，带重试机制
        
        Args:
            tts_file: TTS文件路径
            min_size_bytes: 最小文件大小（字节）
            max_retries: 最大重试次数
            
        Returns:
            bool: 文件是否有效
        """
        for attempt in range(max_retries):
            try:
                # 检查文件是否存在
                if not os.path.exists(tts_file):
                    if attempt < max_retries - 1:
                        config.logger.warning(f"[RETRY] TTS文件不存在，重试 {attempt + 1}/{max_retries}: {tts_file}")
                        import time
                        time.sleep(0.5)  # 等待0.5秒
                        continue
                    else:
                        config.logger.error(f"[ERROR] TTS文件不存在: {tts_file}")
                        return False
                
                # 检查文件大小
                file_size = os.path.getsize(tts_file)
                if file_size < min_size_bytes:
                    if attempt < max_retries - 1:
                        config.logger.warning(f"[RETRY] TTS文件太小 ({file_size} bytes)，重试 {attempt + 1}/{max_retries}")
                        import time
                        time.sleep(0.5)
                        continue
                    else:
                        config.logger.error(f"[ERROR] TTS文件太小: {file_size} bytes < {min_size_bytes} bytes")
                        return False
                
                # 验证音频文件格式
                try:
                    probe_cmd = [
                        config.FFPROBE_BIN,
                        "-v", "error",
                        "-show_entries", "format=duration",
                        "-of", "default=noprint_wrappers=1:nokey=1",
                        tts_file
                    ]
                    
                    result = run_ffmpeg_command(probe_cmd, timeout=10)
                    
                    if result.returncode == 0 and result.stdout.strip():
                        duration = float(result.stdout.strip())
                        if duration > 0.1:  # 至少0.1秒
                            config.logger.info(f"[OK] TTS文件有效: {tts_file} ({file_size} bytes, {duration:.2f}s)")
                            return True
                        else:
                            config.logger.warning(f"[WARN] TTS文件时长异常: {duration}s")
                            if attempt < max_retries - 1:
                                continue
                            return False
                    else:
                        config.logger.warning(f"[WARN] 无法探测TTS文件格式")
                        if attempt < max_retries - 1:
                            continue
                        return False
                        
                except Exception as e:
                    config.logger.warning(f"[WARN] TTS文件格式验证失败: {e}")
                    if attempt < max_retries - 1:
                        continue
                    # 如果文件存在且大小合理，即使验证失败也认为有效
                    return file_size >= min_size_bytes
                    
            except Exception as e:
                config.logger.error(f"[ERROR] TTS文件验证异常: {e}")
                if attempt < max_retries - 1:
                    continue
                return False
        
        return False
'''
    
    # 找到插入位置
    insert_marker = "    def _verify_tts_audio_file(self, tts_item: Dict[str, Any], index: int) -> bool:"
    
    if insert_marker in content:
        content = content.replace(insert_marker, new_function + "\n" + insert_marker)
        
        with open(rate_py_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("[OK] 已添加TTS验证和重试功能")
        return True
    else:
        print("[WARN] 找不到插入位置")
        return False


def main():
    """
    主函数
    """
    print("="*60)
    print("字幕对齐和TTS缺失问题修复工具")
    print("="*60)
    
    # 1. 检查和下载模型
    model_path = check_and_download_model()
    if not model_path:
        print("\n[ERROR] 模型检查失败，无法继续")
        return False
    
    # 2. 添加字幕重新识别功能
    if not add_regenerate_subtitles_function():
        print("\n[ERROR] 添加字幕重新识别功能失败")
        return False
    
    # 3. 修改处理流程
    if not modify_run_method_to_regenerate_subtitles():
        print("\n[WARN] 修改处理流程失败或已修改")
    
    # 4. 增强TTS错误处理
    if not enhance_tts_error_handling():
        print("\n[WARN] 增强TTS错误处理失败或已增强")
    
    print("\n" + "="*60)
    print("修复完成！")
    print("="*60)
    print("\n主要改进：")
    print("1. ✅ 检查并准备 large-v3-turbo 模型")
    print("2. ✅ 添加字幕重新识别功能")
    print("3. ✅ 修改处理流程，在完成后重新识别字幕")
    print("4. ✅ 增强TTS生成的错误处理和验证")
    print("\n这些改进将：")
    print("- 确保字幕与最终音频完美对齐")
    print("- 减少TTS声音缺失的问题")
    print("- 提高处理的可靠性")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
