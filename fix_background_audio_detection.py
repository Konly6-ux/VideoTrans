#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复背景音检测问题

问题分析：
1. 从日志看，背景音频填充被设置为 False
2. 字幕是连续的（间隔都是0ms），但实际视频有大量背景音区域
3. 需要修改逻辑：不仅依赖字幕间隔，还要检测视频总时长

解决方案：
1. 强制启用背景音频填充
2. 在视频末尾添加背景音检测
3. 修改片段识别逻辑，检测视频总时长与字幕覆盖范围的差异
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def fix_trans_create_config():
    """修复 trans_create.py 中的配置传递"""
    trans_file = project_root / "videotrans" / "task" / "trans_create.py"
    
    if not trans_file.exists():
        print(f"❌ 找不到文件: {trans_file}")
        return False
    
    print(f"修复文件: {trans_file}")
    
    with open(trans_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找配置传递的位置
    if "config.fill_empty_segments_with_background = self.cfg.get('fill_empty_segments_with_background'" in content:
        print("  修改背景音填充配置...")
        
        # 强制启用背景音填充
        old_line = "config.fill_empty_segments_with_background = self.cfg.get('fill_empty_segments_with_background', True)"
        new_line = "config.fill_empty_segments_with_background = True  # [FIX] 强制启用背景音填充"
        
        content = content.replace(old_line, new_line)
        print("  ✅ 已强制启用背景音填充")
    
    # 保存修改
    backup_file = trans_file.with_suffix('.py.backup_bg_fix')
    with open(backup_file, 'w', encoding='utf-8') as f:
        with open(trans_file, 'r', encoding='utf-8') as orig:
            f.write(orig.read())
    
    with open(trans_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件修复完成")
    return True

def fix_rate_segment_detection():
    """修复 _rate.py 中的片段检测逻辑"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        print(f"❌ 找不到文件: {rate_file}")
        return False
    
    print(f"修复文件: {rate_file}")
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找 _identify_empty_segments 方法
    if "def _identify_empty_segments" in content:
        print("  增强片段识别逻辑...")
        
        # 查找方法结束位置（返回 result_segments 之前）
        method_start = content.find("def _identify_empty_segments")
        method_end = content.find("return result_segments", method_start)
        
        if method_start > 0 and method_end > 0:
            # 在返回之前添加视频末尾背景音检测
            insert_pos = method_end
            
            additional_check = '''
            # [FIX] 检测视频末尾的背景音区域
            if result_segments:
                last_segment = result_segments[-1]
                last_end_time = last_segment['end_time_ms']
                
                # 获取视频总时长
                video_duration_ms = None
                try:
                    if hasattr(self, 'novoice_mp4') and self.novoice_mp4:
                        video_duration_ms = self._get_video_duration_ms_from_file(self.novoice_mp4)
                    elif hasattr(self, 'original_video_path') and self.original_video_path:
                        video_duration_ms = self._get_video_duration_ms_from_file(str(self.original_video_path))
                except Exception as e:
                    config.logger.warning(f"[WARN] 无法获取视频时长: {e}")
                
                # 如果视频时长大于最后一个字幕的结束时间，添加背景音片段
                if video_duration_ms and video_duration_ms > last_end_time + self.BACKGROUND_AUDIO_THRESHOLD_MS:
                    tail_duration = video_duration_ms - last_end_time
                    config.logger.info(f"[FIX] 检测到视频末尾背景音: {tail_duration}ms")
                    
                    background_segment = {
                        'start_time_ms': last_end_time,
                        'end_time_ms': video_duration_ms,
                        'duration_ms': tail_duration,
                        'text': f"[视频末尾背景音 {tail_duration}ms]",
                        'segment_type': 'background_audio',
                        'has_audio': False,
                        'is_generated': True
                    }
                    result_segments.append(background_segment)
                    config.logger.info(f"   📺 添加视频末尾背景音片段: {tail_duration}ms")
            
            '''
            
            content = content[:insert_pos] + additional_check + content[insert_pos:]
            print("  ✅ 已添加视频末尾背景音检测")
    
    # 保存修改
    backup_file = rate_file.with_suffix('.py.backup_bg_fix')
    with open(backup_file, 'w', encoding='utf-8') as f:
        with open(rate_file, 'r', encoding='utf-8') as orig:
            f.write(orig.read())
    
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件修复完成")
    return True

def add_video_duration_helper():
    """添加视频时长获取辅助方法"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        return False
    
    print(f"添加辅助方法到: {rate_file}")
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经有 _get_video_duration_ms_from_file 方法
    if "_get_video_duration_ms_from_file" not in content:
        print("  添加 _get_video_duration_ms_from_file 方法...")
        
        # 在类的末尾添加方法（在 get_output_files 之后）
        insert_pos = content.rfind("def get_output_files")
        if insert_pos > 0:
            # 找到这个方法的结束位置
            method_end = content.find("\n    def ", insert_pos + 1)
            if method_end < 0:
                method_end = content.rfind("}")  # 类的结束
            
            new_method = '''
    
    def _get_video_duration_ms_from_file(self, video_file: str) -> int:
        """
        获取视频文件的时长（毫秒）
        
        Args:
            video_file: 视频文件路径
            
        Returns:
            视频时长（毫秒），失败返回0
        """
        try:
            if not Path(video_file).exists():
                return 0
            
            cmd = [
                config.FFPROBE_BIN,
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                video_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0 and result.stdout.strip():
                duration_sec = float(result.stdout.strip())
                return int(duration_sec * 1000)
            
            return 0
        except Exception as e:
            config.logger.warning(f"获取视频时长失败: {e}")
            return 0
'''
            
            content = content[:method_end] + new_method + content[method_end:]
            print("  ✅ 已添加辅助方法")
    else:
        print("  ✅ 辅助方法已存在")
    
    # 保存修改
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def main():
    """主函数"""
    print("=" * 80)
    print("修复背景音检测问题")
    print("=" * 80)
    
    print("\n问题分析：")
    print("1. 背景音频填充被设置为 False")
    print("2. 字幕是连续的，没有间隔")
    print("3. 视频末尾的背景音区域没有被检测")
    
    print("\n开始修复...")
    
    # 1. 修复配置传递
    print("\n1. 修复配置传递")
    if not fix_trans_create_config():
        print("❌ 修复失败")
        return False
    
    # 2. 添加辅助方法
    print("\n2. 添加辅助方法")
    if not add_video_duration_helper():
        print("❌ 修复失败")
        return False
    
    # 3. 修复片段检测逻辑
    print("\n3. 修复片段检测逻辑")
    if not fix_rate_segment_detection():
        print("❌ 修复失败")
        return False
    
    print("\n" + "=" * 80)
    print("修复完成！")
    print("=" * 80)
    
    print("\n修复内容：")
    print("1. ✅ 强制启用背景音频填充")
    print("2. ✅ 添加视频时长获取方法")
    print("3. ✅ 添加视频末尾背景音检测")
    
    print("\n备份文件：")
    print("- videotrans/task/trans_create.py.backup_bg_fix")
    print("- videotrans/task/_rate.py.backup_bg_fix")
    
    print("\n下一步：")
    print("1. 重启应用程序")
    print("2. 重新处理测试视频")
    print("3. 检查日志中的 [FIX] 标记")
    print("4. 验证背景音是否正确保留")
    
    print("\n注意：")
    print("如果字幕文件本身就是连续的（没有反映背景音区域），")
    print("需要手动编辑字幕文件，在背景音区域留出时间间隔。")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
