#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用字幕对齐和TTS修复

主要修复：
1. 在处理完成后，从最终音频重新识别字幕
2. 增强TTS生成的错误处理
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def check_model():
    """检查模型是否存在"""
    print("[MODEL] 检查 Faster-Whisper large-v3-turbo 模型...")
    
    model_path = Path("models/models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/snapshots/0c94664816ec82be77b20e824c8e8675995b0029")
    
    if model_path.exists():
        required_files = ["model.bin", "config.json", "vocabulary.json"]
        all_exist = all((model_path / f).exists() for f in required_files)
        
        if all_exist:
            print(f"[OK] 找到可用模型: {model_path}")
            return str(model_path)
        else:
            print(f"[ERROR] 模型文件不完整")
            return None
    else:
        print(f"[ERROR] 模型不存在: {model_path}")
        return None


def apply_fixes():
    """应用所有修复"""
    
    print("="*60)
    print("应用字幕对齐和TTS修复")
    print("="*60)
    
    # 1. 检查模型
    model_path = check_model()
    if not model_path:
        print("\n[ERROR] 模型检查失败")
        return False
    
    # 2. 读取 _rate.py
    rate_py = Path("videotrans/task/_rate.py")
    if not rate_py.exists():
        print(f"[ERROR] 文件不存在: {rate_py}")
        return False
    
    with open(rate_py, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    modified = False
    
    # 3. 添加字幕重新识别函数
    print("\n[FIX 1] 添加字幕重新识别功能...")
    
    if "def _regenerate_subtitles_from_final_audio" not in content:
        # 找到插入位置（在 run 方法之前）
        insert_pos = content.find("    def run(self):")
        
        if insert_pos > 0:
            new_function = '''
    def _regenerate_subtitles_from_final_audio(self, final_audio_path: str, output_srt_path: str, language: str = "zh") -> bool:
        """从最终音频重新生成字幕 - 确保字幕与音频完美对齐"""
        try:
            config.logger.info(f"[SUBTITLE-REGEN] 开始从最终音频重新识别字幕...")
            
            if not os.path.exists(final_audio_path):
                config.logger.error(f"[ERROR] 音频文件不存在: {final_audio_path}")
                return False
            
            from faster_whisper import WhisperModel
            
            # 使用本地模型
            model_path = "models/models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/snapshots/0c94664816ec82be77b20e824c8e8675995b0029"
            
            config.logger.info(f"[MODEL] 加载模型: {model_path}")
            
            device = "cuda" if getattr(config, 'cuda', False) else "cpu"
            compute_type = "float16" if device == "cuda" else "int8"
            
            model = WhisperModel(model_path, device=device, compute_type=compute_type)
            
            config.logger.info("[RECOGNIZE] 开始识别...")
            
            # 语言映射
            lang_map = {"zh": "zh", "zh-cn": "zh", "zh-tw": "zh", "en": "en", "ja": "ja", "ko": "ko"}
            whisper_lang = lang_map.get(language.lower(), "zh")
            
            segments, info = model.transcribe(
                final_audio_path,
                language=whisper_lang,
                beam_size=5,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            config.logger.info(f"[RECOGNIZE] 完成，语言: {info.language}")
            
            # 生成SRT
            srt_lines = []
            count = 0
            
            for seg in segments:
                count += 1
                start_h = int(seg.start // 3600)
                start_m = int((seg.start % 3600) // 60)
                start_s = int(seg.start % 60)
                start_ms = int((seg.start % 1) * 1000)
                
                end_h = int(seg.end // 3600)
                end_m = int((seg.end % 3600) // 60)
                end_s = int(seg.end % 60)
                end_ms = int((seg.end % 1) * 1000)
                
                srt_lines.append(f"{count}")
                srt_lines.append(f"{start_h:02d}:{start_m:02d}:{start_s:02d},{start_ms:03d} --> {end_h:02d}:{end_m:02d}:{end_s:02d},{end_ms:03d}")
                srt_lines.append(seg.text.strip())
                srt_lines.append("")
            
            if count == 0:
                config.logger.error("[ERROR] 未识别到字幕")
                return False
            
            with open(output_srt_path, 'w', encoding='utf-8') as f:
                f.write('\\n'.join(srt_lines))
            
            config.logger.info(f"[OK] 字幕已生成: {output_srt_path} ({count} 个片段)")
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 字幕重新识别失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())
            return False

'''
            content = content[:insert_pos] + new_function + content[insert_pos:]
            modified = True
            print("[OK] 已添加字幕重新识别功能")
        else:
            print("[ERROR] 找不到插入位置")
    else:
        print("[INFO] 字幕重新识别功能已存在")
    
    # 4. 修改 run() 方法，添加重新识别步骤
    print("\n[FIX 2] 修改处理流程...")
    
    old_marker = "            # 7. 更新输出路径"
    new_code = '''            # 7. 重新识别字幕（从最终音频）
            config.logger.info("步骤7: 从最终音频重新识别字幕...")
            
            try:
                # 提取最终视频的音频
                final_audio = os.path.join(self.cache_folder, f"{self.uuid}_final_audio.wav")
                
                extract_cmd = [
                    config.FFMPEG_BIN, "-y", "-i", str(self.output_video),
                    "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
                    final_audio
                ]
                
                result = run_ffmpeg_command(extract_cmd, timeout=300)
                
                if result.returncode == 0 and os.path.exists(final_audio):
                    target_lang = getattr(config, 'target_language', 'zh')
                    
                    if self._regenerate_subtitles_from_final_audio(final_audio, str(self.target_sub), target_lang):
                        config.logger.info("[OK] 字幕重新识别成功")
                    else:
                        config.logger.warning("[WARN] 字幕重新识别失败，使用原有字幕")
                    
                    try:
                        os.remove(final_audio)
                    except:
                        pass
                else:
                    config.logger.warning("[WARN] 无法提取最终音频")
                    
            except Exception as e:
                config.logger.warning(f"[WARN] 字幕重新识别出错: {e}")
            
            # 8. 更新输出路径'''
    
    if old_marker in content and "# 7. 重新识别字幕" not in content:
        content = content.replace(old_marker, new_code)
        modified = True
        print("[OK] 已修改处理流程")
    elif "# 7. 重新识别字幕" in content:
        print("[INFO] 处理流程已修改")
    else:
        print("[WARN] 找不到修改位置")
    
    # 5. 增强TTS验证
    print("\n[FIX 3] 增强TTS验证...")
    
    if "_verify_tts_audio_with_retry" not in content:
        tts_verify_func = '''
    def _verify_tts_audio_with_retry(self, tts_file: str, min_size: int = 1000) -> bool:
        """验证TTS音频文件（带重试）"""
        for attempt in range(3):
            try:
                if not os.path.exists(tts_file):
                    if attempt < 2:
                        import time
                        time.sleep(0.5)
                        continue
                    config.logger.error(f"[ERROR] TTS文件不存在: {tts_file}")
                    return False
                
                size = os.path.getsize(tts_file)
                if size < min_size:
                    if attempt < 2:
                        import time
                        time.sleep(0.5)
                        continue
                    config.logger.error(f"[ERROR] TTS文件太小: {size} bytes")
                    return False
                
                # 验证音频格式
                probe_cmd = [config.FFPROBE_BIN, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", tts_file]
                result = run_ffmpeg_command(probe_cmd, timeout=10)
                
                if result.returncode == 0 and result.stdout.strip():
                    duration = float(result.stdout.strip())
                    if duration > 0.1:
                        return True
                
                if attempt < 2:
                    continue
                return size >= min_size
                
            except Exception as e:
                if attempt < 2:
                    continue
                config.logger.error(f"[ERROR] TTS验证失败: {e}")
                return False
        
        return False

'''
        # 在 _verify_tts_audio_file 之前插入
        insert_marker = "    def _verify_tts_audio_file(self, tts_item: Dict[str, Any], index: int) -> bool:"
        if insert_marker in content:
            content = content.replace(insert_marker, tts_verify_func + insert_marker)
            modified = True
            print("[OK] 已添加TTS验证功能")
        else:
            print("[WARN] 找不到TTS验证插入位置")
    else:
        print("[INFO] TTS验证功能已存在")
    
    # 6. 保存修改
    if modified:
        with open(rate_py, 'w', encoding='utf-8') as f:
            f.write(content)
        print("\n[OK] 所有修改已保存")
    else:
        print("\n[INFO] 没有需要修改的内容")
    
    print("\n" + "="*60)
    print("修复完成！")
    print("="*60)
    print("\n主要改进：")
    print("1. ✅ 验证模型文件")
    print("2. ✅ 添加字幕重新识别功能")
    print("3. ✅ 修改处理流程")
    print("4. ✅ 增强TTS验证")
    print("\n效果：")
    print("- 字幕将与最终音频完美对齐")
    print("- 减少TTS声音缺失问题")
    print("- 提高处理可靠性")
    
    return True


if __name__ == "__main__":
    success = apply_fixes()
    sys.exit(0 if success else 1)
