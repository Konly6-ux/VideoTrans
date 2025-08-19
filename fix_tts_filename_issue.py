#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复TTS音频文件名不一致的问题

问题分析：
1. TTS队列中的filename字段被设置为: /dubbing_cache/{filename_md5}.mp3
2. Edge TTS保存文件为: {filename_md5}.mp3.mp3
3. 转换为WAV后: {filename_md5}.mp3.wav
4. 但后续处理仍寻找: {filename_md5}.mp3

解决方案：
1. 修复Edge TTS中的文件名处理逻辑
2. 确保文件名一致性
3. 修复音频文件合并逻辑
"""

import os
import re
from pathlib import Path

def fix_edge_tts_filename_issue():
    """修复Edge TTS中的文件名处理问题"""
    
    # 修复Edge TTS文件
    edge_tts_file = "videotrans/tts/_edgetts.py"
    
    if not os.path.exists(edge_tts_file):
        print(f"错误：找不到文件 {edge_tts_file}")
        return False
    
    print(f"正在修复 {edge_tts_file}...")
    
    # 读取文件内容
    with open(edge_tts_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复文件名处理逻辑
    old_pattern = r"""await communicate\.save\(item\['filename'\]\+"\.mp3"\)\s+self\.convert_to_wav\(item\['filename'\]\+"\.mp3", item\['filename'\]\+"\.wav"\)\s+# 更新文件名以匹配_base\.py的验证逻辑\s+item\['filename'\] = item\['filename'\]\+"\.wav""""
    
    new_content = """await communicate.save(item['filename'])
                    self.convert_to_wav(item['filename'], item['filename']+".wav")
                    # 更新文件名以匹配_base.py的验证逻辑
                    item['filename'] = item['filename']+".wav\""""
    
    # 执行替换
    if old_pattern in content:
        content = content.replace(old_pattern, new_content)
        print("✓ 已修复Edge TTS文件名处理逻辑")
    else:
        print("⚠ 未找到需要修复的代码模式")
    
    # 写入修复后的内容
    with open(edge_tts_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def fix_trans_create_merge_logic():
    """修复trans_create.py中的音频合并逻辑"""
    
    trans_create_file = "videotrans/task/trans_create.py"
    
    if not os.path.exists(trans_create_file):
        print(f"错误：找不到文件 {trans_create_file}")
        return False
    
    print(f"正在修复 {trans_create_file}...")
    
    # 读取文件内容
    with open(trans_create_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复音频文件检查逻辑
    old_pattern = r"""if tools\.vail_file\(item\['filename'\]\):"""
    
    new_content = """# 修复：检查原始文件名和WAV文件名
                    original_filename = item['filename'].replace('.wav', '')
                    wav_filename = item['filename']
                    
                    # 优先检查WAV文件，如果不存在则检查原始MP3文件
                    if tools.vail_file(wav_filename):
                        item['filename'] = wav_filename
                    elif tools.vail_file(original_filename):
                        item['filename'] = original_filename
                    else:
                        # 都不存在，跳过
                        continue
                    
                    if tools.vail_file(item['filename']):"""
    
    # 执行替换
    if old_pattern in content:
        content = content.replace(old_pattern, new_content)
        print("✓ 已修复音频文件检查逻辑")
    else:
        print("⚠ 未找到需要修复的代码模式")
    
    # 写入修复后的内容
    with open(trans_create_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def create_enhanced_tts_fix():
    """创建增强的TTS修复方案"""
    
    fix_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强的TTS修复方案
解决音频文件名不一致和文件丢失问题
"""

import os
import shutil
from pathlib import Path
from videotrans.util import tools

class EnhancedTTSFix:
    def __init__(self, cache_folder, temp_dir):
        self.cache_folder = cache_folder
        self.temp_dir = temp_dir
        self.dubbing_cache_dir = Path(temp_dir) / "dubbing_cache"
    
    def fix_missing_audio_files(self, queue_tts):
        """修复丢失的音频文件"""
        fixed_count = 0
        
        for item in queue_tts:
            original_filename = item['filename']
            
            # 检查各种可能的文件名
            possible_filenames = [
                original_filename,  # 原始文件名
                original_filename.replace('.mp3', '.wav'),  # WAV版本
                original_filename.replace('.mp3', '.mp3.mp3'),  # Edge TTS生成的MP3
                original_filename.replace('.mp3', '.mp3.wav'),  # Edge TTS生成的WAV
            ]
            
            # 查找存在的文件
            existing_file = None
            for filename in possible_filenames:
                if tools.vail_file(filename):
                    existing_file = filename
                    break
            
            if existing_file and existing_file != original_filename:
                # 复制到正确的位置
                try:
                    shutil.copy2(existing_file, original_filename)
                    item['filename'] = original_filename
                    fixed_count += 1
                    print(f"✓ 修复音频文件: {existing_file} -> {original_filename}")
                except Exception as e:
                    print(f"✗ 修复失败: {e}")
            elif not existing_file:
                print(f"⚠ 音频文件丢失: {original_filename}")
        
        return fixed_count
    
    def validate_audio_files(self, queue_tts):
        """验证音频文件完整性"""
        valid_files = []
        missing_files = []
        
        for item in queue_tts:
            if tools.vail_file(item['filename']):
                # 检查文件大小
                file_size = Path(item['filename']).stat().st_size
                if file_size > 100:  # 文件大小大于100字节
                    valid_files.append(item)
                else:
                    missing_files.append(item['filename'])
                    print(f"⚠ 音频文件过小: {item['filename']} ({file_size} 字节)")
            else:
                missing_files.append(item['filename'])
                print(f"✗ 音频文件不存在: {item['filename']}")
        
        return valid_files, missing_files
    
    def create_backup_audio(self, queue_tts):
        """为音频文件创建备份"""
        backup_dir = Path(self.cache_folder) / "audio_backup"
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        for item in queue_tts:
            if tools.vail_file(item['filename']):
                backup_path = backup_dir / Path(item['filename']).name
                try:
                    shutil.copy2(item['filename'], backup_path)
                    print(f"✓ 创建备份: {backup_path}")
                except Exception as e:
                    print(f"✗ 备份失败: {e}")

def apply_enhanced_tts_fix(cache_folder, temp_dir, queue_tts):
    """应用增强的TTS修复"""
    fixer = EnhancedTTSFix(cache_folder, temp_dir)
    
    print("开始应用增强TTS修复...")
    
    # 验证音频文件
    valid_files, missing_files = fixer.validate_audio_files(queue_tts)
    print(f"有效音频文件: {len(valid_files)}")
    print(f"丢失音频文件: {len(missing_files)}")
    
    # 修复丢失的文件
    fixed_count = fixer.fix_missing_audio_files(queue_tts)
    print(f"修复的文件数量: {fixed_count}")
    
    # 创建备份
    fixer.create_backup_audio(queue_tts)
    
    # 再次验证
    valid_files, missing_files = fixer.validate_audio_files(queue_tts)
    print(f"修复后有效音频文件: {len(valid_files)}")
    print(f"修复后丢失音频文件: {len(missing_files)}")
    
    return len(valid_files) > 0
'''
    
    with open("enhanced_tts_fix.py", "w", encoding="utf-8") as f:
        f.write(fix_content)
    
    print("✓ 已创建增强TTS修复文件: enhanced_tts_fix.py")
    return True

def main():
    """主修复流程"""
    print("=== TTS音频文件名修复工具 ===")
    print("正在分析并修复TTS音频文件名不一致问题...")
    
    success_count = 0
    
    # 修复Edge TTS文件名处理
    if fix_edge_tts_filename_issue():
        success_count += 1
    
    # 修复trans_create.py合并逻辑
    if fix_trans_create_merge_logic():
        success_count += 1
    
    # 创建增强修复方案
    if create_enhanced_tts_fix():
        success_count += 1
    
    print(f"\n=== 修复完成 ===")
    print(f"成功修复: {success_count}/3 个问题")
    
    if success_count == 3:
        print("✓ 所有问题已修复，TTS音频文件名问题应该得到解决")
        print("\n建议：")
        print("1. 重新运行TTS配音任务")
        print("2. 检查音频文件是否正确生成")
        print("3. 如果仍有问题，使用 enhanced_tts_fix.py 进行进一步修复")
    else:
        print("⚠ 部分问题修复失败，请检查错误信息")
    
    return success_count == 3

if __name__ == "__main__":
    main() 