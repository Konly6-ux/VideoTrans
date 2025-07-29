#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量处理优化器
确保批量处理时文本内容完整
"""

import os
import json
from pathlib import Path
from typing import List, Dict

class BatchProcessingOptimizer:
    """批量处理优化器"""
    
    def __init__(self):
        self.supported_video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}
        self.supported_subtitle_extensions = {'.srt', '.ass', '.vtt'}
    
    def scan_folder_for_tasks(self, folder_path: str) -> List[Dict]:
        """扫描文件夹生成批量处理任务"""
        try:
            folder = Path(folder_path)
            files_by_name = {}
            
            # 收集所有文件
            for file_path in folder.iterdir():
                if file_path.is_file():
                    name = file_path.stem  # 不带扩展名的文件名
                    ext = file_path.suffix.lower()
                    
                    if name not in files_by_name:
                        files_by_name[name] = []
                    files_by_name[name].append((file_path, ext))
            
            # 生成任务
            batch_tasks = []
            valid_tasks = 0
            errors = []
            
            for name, files in files_by_name.items():
                if len(files) > 2:
                    errors.append(f"[ERROR] {name}: 同名文件超过2个")
                    continue
                
                video_file = None
                subtitle_file = None
                
                for file_path, ext in files:
                    if ext in self.supported_video_extensions:
                        if video_file is None:
                            video_file = file_path
                        else:
                            errors.append(f"[ERROR] {name}: 多个视频文件")
                            break
                    elif ext in self.supported_subtitle_extensions:
                        if subtitle_file is None:
                            subtitle_file = file_path
                        else:
                            errors.append(f"[ERROR] {name}: 多个字幕文件")
                            break
                else:
                    # 只有视频文件才创建任务
                    if video_file:
                        task = {
                            'name': name,
                            'video_path': str(video_file),
                            'subtitle_path': str(subtitle_file) if subtitle_file else None,
                            'status': 'pending'
                        }
                        batch_tasks.append(task)
                        valid_tasks += 1
            
            print(f"[OK] 扫描完成: 发现 {valid_tasks} 个有效任务")
            for error in errors:
                print(error)
            
            return batch_tasks
            
        except Exception as e:
            print(f"[ERROR] 扫描文件夹失败: {e}")
            return []
    
    def validate_task_content(self, task: Dict) -> bool:
        """验证任务内容完整性"""
        try:
            video_path = task.get('video_path')
            subtitle_path = task.get('subtitle_path')
            
            # 检查视频文件
            if not os.path.exists(video_path):
                print(f"[ERROR] 视频文件不存在: {video_path}")
                return False
            
            # 检查字幕文件（如果存在）
            if subtitle_path and not os.path.exists(subtitle_path):
                print(f"[ERROR] 字幕文件不存在: {subtitle_path}")
                return False
            
            # 检查字幕内容（如果存在）
            if subtitle_path:
                try:
                    from videotrans.util import tools
                    subs = tools.get_subtitle_from_srt(subtitle_path)
                    
                    if not subs:
                        print(f"[WARN] 字幕文件为空: {subtitle_path}")
                        return False
                    
                    # 检查字幕文本内容
                    empty_count = 0
                    for sub in subs:
                        if not sub.get('text') or len(sub['text'].strip()) < 2:
                            empty_count += 1
                    
                    if empty_count > 0:
                        print(f"[WARN] 字幕文件包含 {empty_count} 条空内容: {subtitle_path}")
                    
                except Exception as e:
                    print(f"[ERROR] 字幕文件解析失败: {e}")
                    return False
            
            return True
            
        except Exception as e:
            print(f"[ERROR] 验证任务失败: {e}")
            return False
    
    def optimize_batch_settings(self, tasks: List[Dict]) -> Dict:
        """优化批量处理设置"""
        settings = {
            'enable_text_validation': True,
            'min_text_length': 2,
            'max_text_length': 500,
            'preserve_original_text': True,
            'enhanced_tts_processing': True
        }
        
        # 根据任务数量调整设置
        if len(tasks) > 10:
            settings['batch_size'] = 5
        elif len(tasks) > 5:
            settings['batch_size'] = 3
        else:
            settings['batch_size'] = 1
        
        return settings

# 使用示例
if __name__ == "__main__":
    optimizer = BatchProcessingOptimizer()
    print("[OK] 批量处理优化器创建完成")
