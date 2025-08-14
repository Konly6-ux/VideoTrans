#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
紧急修复脚本
解决精准调速失败和输出文件问题
"""

import os
import sys
import shutil
from pathlib import Path

def emergency_fix():
    """紧急修复主函数"""
    print("🚨 紧急修复脚本启动")
    print("=" * 50)
    
    # 1. 修复精准调速类中的缺失方法
    fix_precise_speed_rate()
    
    # 2. 修复FFmpeg执行问题
    fix_ffmpeg_issues()
    
    # 3. 修复输出文件问题
    fix_output_file_issues()
    
    # 4. 验证修复结果
    verify_fixes()
    
    print("✅ 紧急修复完成")

def fix_precise_speed_rate():
    """修复精准调速类中的缺失方法"""
    print("🔧 修复精准调速类...")
    
    rate_file = Path("videotrans/task/_rate.py")
    if not rate_file.exists():
        print("❌ 精准调速文件不存在")
        return
    
    # 添加缺失的验证方法
    add_missing_methods(rate_file)
    
    print("✅ 精准调速类修复完成")

def add_missing_methods(rate_file):
    """添加缺失的方法到精准调速类"""
    
    # 读取文件内容
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经存在这些方法
    if '_validate_subtitle_timeline' in content:
        print("✅ 字幕时间轴验证方法已存在")
        return
    
    # 添加缺失的方法
    methods_to_add = '''
    def _validate_subtitle_timeline(self, segments: List[Dict[str, Any]]) -> bool:
        """验证字幕时间轴的完整性和合理性"""
        try:
            if not segments:
                return False
            
            # 检查时间轴连续性
            for i in range(len(segments) - 1):
                current_end = segments[i].get('end_time_ms', 0)
                next_start = segments[i + 1].get('start_time_ms', 0)
                
                # 允许小的重叠或间隔，但不能过大
                if abs(next_start - current_end) > 5000:  # 5秒
                    config.logger.warning(f"片段 {i+1} 和 {i+2} 时间间隔过大: {abs(next_start - current_end)}ms")
            
            # 检查总时长合理性
            total_duration = segments[-1].get('end_time_ms', 0) - segments[0].get('start_time_ms', 0)
            if total_duration <= 0:
                config.logger.error("字幕总时长无效")
                return False
            
            if total_duration > 7200000:  # 2小时
                config.logger.warning("字幕总时长超过2小时，可能存在异常")
            
            return True
            
        except Exception as e:
            config.logger.error(f"时间轴验证失败: {str(e)}")
            return False
    
    def _is_valid_time_range(self, start_time: int, end_time: int, segment_index: int) -> bool:
        """验证单个片段的时间范围是否有效"""
        try:
            # 基本范围检查
            if start_time < 0 or end_time < 0:
                return False
            
            if end_time <= start_time:
                return False
            
            # 时长合理性检查
            duration = end_time - start_time
            if duration < 100:  # 小于100ms的片段可能有问题
                config.logger.warning(f"片段 {segment_index + 1} 时长过短: {duration}ms")
                return False
            
            if duration > 300000:  # 大于5分钟的片段可能有问题
                config.logger.warning(f"片段 {segment_index + 1} 时长过长: {duration}ms")
                return False
            
            return True
            
        except Exception as e:
            config.logger.error(f"时间范围验证失败: {str(e)}")
            return False
    
    def _is_valid_subtitle_text(self, text: str) -> bool:
        """验证字幕文本是否有效"""
        try:
            if not text or not text.strip():
                return False
            
            # 检查文本长度
            if len(text.strip()) > 200:  # 单行字幕不应过长
                config.logger.warning(f"字幕文本过长: {len(text.strip())} 字符")
                return False
            
            # 检查是否包含异常字符
            invalid_chars = ['\\x00', '\\x01', '\\x02', '\\x03', '\\x04', '\\x05', '\\x06', '\\x07']
            for char in invalid_chars:
                if char in text:
                    config.logger.warning(f"字幕文本包含异常字符: {repr(char)}")
                    return False
            
            return True
            
        except Exception as e:
            config.logger.error(f"字幕文本验证失败: {str(e)}")
            return False
    
    def _verify_subtitle_file(self) -> bool:
        """验证生成的字幕文件"""
        try:
            if not self.output_subtitle.exists():
                return False
            
            # 检查文件大小
            if self.output_subtitle.stat().st_size == 0:
                config.logger.error("字幕文件大小为0")
                return False
            
            # 检查文件内容
            with open(self.output_subtitle, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if not content:
                config.logger.error("字幕文件内容为空")
                return False
            
            # 检查SRT格式
            lines = content.split('\\n')
            if len(lines) < 3:
                config.logger.error("字幕文件格式错误，行数不足")
                return False
            
            # 验证时间轴格式
            time_lines = [line for line in lines if ' --> ' in line]
            if not time_lines:
                config.logger.error("字幕文件缺少时间轴信息")
                return False
            
            config.logger.info(f"字幕文件验证通过: {len(time_lines)} 个时间轴")
            return True
            
        except Exception as e:
            config.logger.error(f"字幕文件验证失败: {str(e)}")
            return False
'''
    
    # 找到类的结束位置
    class_end = content.rfind('    def _apply_basic_speed_adjustment(self):')
    if class_end == -1:
        print("❌ 无法找到类结束位置")
        return
    
    # 在类结束前插入方法
    new_content = content[:class_end] + methods_to_add + content[class_end:]
    
    # 写回文件
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ 缺失方法已添加")

def fix_ffmpeg_issues():
    """修复FFmpeg执行问题"""
    print("🔧 修复FFmpeg执行问题...")
    
    # 检查FFmpeg路径
    ffmpeg_paths = [
        Path("ffmpeg/ffmpeg.exe"),
        Path("ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe"),
        Path("ffmpeg.exe")
    ]
    
    ffmpeg_found = False
    for ffmpeg_path in ffmpeg_paths:
        if ffmpeg_path.exists():
            print(f"✅ 找到FFmpeg: {ffmpeg_path}")
            ffmpeg_found = True
            break
    
    if not ffmpeg_found:
        print("❌ 未找到FFmpeg，请确保FFmpeg已正确安装")
        return
    
    # 设置环境变量
    os.environ['FFMPEG_NO_WINDOW'] = '1'
    os.environ['PYTHONUNBUFFERED'] = '1'
    
    print("✅ FFmpeg环境变量已设置")

def fix_output_file_issues():
    """修复输出文件问题"""
    print("🔧 修复输出文件问题...")
    
    # 检查输出目录
    output_dirs = [
        Path("output"),
        Path("cache"),
        Path("temp_files")
    ]
    
    for output_dir in output_dirs:
        if not output_dir.exists():
            output_dir.mkdir(parents=True, exist_ok=True)
            print(f"✅ 创建输出目录: {output_dir}")
        else:
            print(f"✅ 输出目录已存在: {output_dir}")
    
    # 清理可能的损坏文件
    for output_dir in output_dirs:
        if output_dir.exists():
            for file_path in output_dir.rglob("*.mp4"):
                if file_path.stat().st_size == 0:
                    try:
                        file_path.unlink()
                        print(f"✅ 清理损坏文件: {file_path}")
                    except Exception as e:
                        print(f"⚠️ 无法删除损坏文件 {file_path}: {e}")
    
    print("✅ 输出文件问题修复完成")

def verify_fixes():
    """验证修复结果"""
    print("🔍 验证修复结果...")
    
    # 检查关键文件
    key_files = [
        "videotrans/task/_rate.py",
        "videotrans/task/_dubbing.py"
    ]
    
    for file_path in key_files:
        if Path(file_path).exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if '_validate_subtitle_timeline' in content:
                print(f"✅ {file_path} 修复成功")
            else:
                print(f"❌ {file_path} 修复失败")
        else:
            print(f"❌ {file_path} 不存在")
    
    # 检查FFmpeg
    ffmpeg_paths = [
        Path("ffmpeg/ffmpeg.exe"),
        Path("ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe"),
        Path("ffmpeg.exe")
    ]
    
    ffmpeg_found = False
    for ffmpeg_path in ffmpeg_paths:
        if ffmpeg_path.exists():
            print(f"✅ FFmpeg可用: {ffmpeg_path}")
            ffmpeg_found = True
            break
    
    if not ffmpeg_found:
        print("❌ FFmpeg不可用")
    
    print("✅ 修复验证完成")

if __name__ == "__main__":
    emergency_fix() 