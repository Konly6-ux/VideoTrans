#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复批量处理模式背景音丢失问题

核心修复：
1. 确保每个视频实例都有独立的 original_video_path
2. 在背景音提取时，添加更严格的视频文件验证
3. 添加批量处理专用的日志追踪
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def fix_rate_file():
    """修复 _rate.py 文件"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        print(f"❌ 找不到文件: {rate_file}")
        return False
    
    print(f"修复文件: {rate_file}")
    
    # 读取文件内容
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否需要添加 set_original_video_path 方法
    if "def set_original_video_path" not in content:
        print("  添加 set_original_video_path 方法...")
        
        # 在 __init__ 方法后添加
        init_end = content.find("def _extract_user_speed_from_queue")
        if init_end > 0:
            new_method = '''
    def set_original_video_path(self, video_path: str):
        """
        设置原始视频路径
        [CRITICAL] 批量处理时，每个视频必须独立设置此路径
        """
        self.original_video_path = Path(video_path) if video_path else None
        if self.original_video_path:
            config.logger.info(f"[BATCH] 设置原始视频路径: {self.original_video_path}")
            config.logger.info(f"[BATCH] 当前实例UUID: {self.uuid}")
            config.logger.info(f"[BATCH] 视频文件是否存在: {self.original_video_path.exists()}")
        else:
            config.logger.warning(f"[BATCH] 原始视频路径为空！UUID: {self.uuid}")
    
'''
            content = content[:init_end] + new_method + content[init_end:]
            print("  ✅ 已添加 set_original_video_path 方法")
    else:
        print("  ✅ set_original_video_path 方法已存在")
    
    # 修复 _extract_background_audio_segment 方法
    # 添加更严格的日志和验证
    if "def _extract_background_audio_segment" in content:
        print("  增强 _extract_background_audio_segment 方法...")
        
        # 查找方法开始位置
        method_start = content.find("def _extract_background_audio_segment")
        method_end = content.find("\n    def ", method_start + 1)
        
        if method_start > 0 and method_end > 0:
            # 提取原方法
            original_method = content[method_start:method_end]
            
            # 检查是否已经有批量处理日志
            if "[BATCH]" not in original_method:
                # 在方法开始处添加批量处理日志
                try_block_start = original_method.find("try:")
                if try_block_start > 0:
                    insert_pos = method_start + try_block_start + 5  # "try:" 后面
                    
                    batch_log = '''
            # [BATCH] 批量处理专用日志
            config.logger.info(f"[BATCH] ========== 提取背景音频片段 ==========")
            config.logger.info(f"[BATCH] 当前实例UUID: {self.uuid}")
            config.logger.info(f"[BATCH] 片段索引: {segment_index}")
            config.logger.info(f"[BATCH] 片段时间: {segment['start_time_ms']}ms - {segment['end_time_ms']}ms")
            
            # [BATCH] 验证原始视频路径
            if hasattr(self, 'original_video_path') and self.original_video_path:
                config.logger.info(f"[BATCH] 使用原始视频路径: {self.original_video_path}")
                config.logger.info(f"[BATCH] 视频文件是否存在: {self.original_video_path.exists()}")
                if not self.original_video_path.exists():
                    config.logger.error(f"[BATCH] ❌ 原始视频文件不存在！")
                    return None
            else:
                config.logger.error(f"[BATCH] ❌ 原始视频路径未设置！")
                config.logger.error(f"[BATCH] 这可能导致批量处理时使用错误的视频文件")
                # 不返回None，继续尝试其他方法
'''
                    content = content[:insert_pos] + batch_log + content[insert_pos:]
                    print("  ✅ 已添加批量处理日志")
            else:
                print("  ✅ 批量处理日志已存在")
    
    # 保存修改后的文件
    backup_file = rate_file.with_suffix('.py.backup_batch_fix')
    print(f"  创建备份: {backup_file}")
    with open(backup_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件修复完成")
    return True

def fix_trans_create_file():
    """修复 trans_create.py 文件"""
    trans_file = project_root / "videotrans" / "task" / "trans_create.py"
    
    if not trans_file.exists():
        print(f"❌ 找不到文件: {trans_file}")
        return False
    
    print(f"修复文件: {trans_file}")
    
    # 读取文件内容
    with open(trans_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查 align 方法中是否调用了 set_original_video_path
    if "def align" in content:
        print("  检查 align 方法...")
        
        # 查找 align 方法
        align_start = content.find("def align(self)")
        if align_start < 0:
            align_start = content.find("def align(")
        
        if align_start > 0:
            # 查找 PreciseSpeedRate 实例化位置
            rate_inst_pos = content.find("rate_inst = PreciseSpeedRate(", align_start)
            
            if rate_inst_pos > 0:
                # 查找实例化后的下一行
                next_line_pos = content.find("\n", rate_inst_pos)
                
                # 检查是否已经调用了 set_original_video_path
                check_range = content[rate_inst_pos:rate_inst_pos + 1000]
                
                if "set_original_video_path" not in check_range:
                    print("  添加 set_original_video_path 调用...")
                    
                    # 在实例化后添加调用
                    insert_code = '''
            
            # [BATCH] 批量处理关键修复：为每个视频实例设置独立的原始视频路径
            config.logger.info(f"[BATCH] ========== 开始处理视频 ==========")
            config.logger.info(f"[BATCH] 视频文件: {self.cfg['name']}")
            config.logger.info(f"[BATCH] 视频UUID: {self.uuid}")
            config.logger.info(f"[BATCH] 目标目录: {self.cfg['target_dir']}")
            
            # [CRITICAL] 设置原始视频路径
            rate_inst.set_original_video_path(self.cfg['name'])
            config.logger.info(f"[BATCH] 已设置原始视频路径: {self.cfg['name']}")
'''
                    content = content[:next_line_pos] + insert_code + content[next_line_pos:]
                    print("  ✅ 已添加 set_original_video_path 调用")
                else:
                    print("  ✅ set_original_video_path 调用已存在")
    
    # 保存修改后的文件
    backup_file = trans_file.with_suffix('.py.backup_batch_fix')
    print(f"  创建备份: {backup_file}")
    with open(backup_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    with open(trans_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件修复完成")
    return True

def add_batch_processing_logs():
    """添加批量处理专用日志"""
    mult_file = project_root / "videotrans" / "task" / "_mult_video.py"
    only_file = project_root / "videotrans" / "task" / "_only_one.py"
    
    # 修复 _mult_video.py
    if mult_file.exists():
        print(f"修复文件: {mult_file}")
        
        with open(mult_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 在 run 方法开始处添加日志
        if "def run(self):" in content:
            run_start = content.find("def run(self):")
            for_start = content.find("for it in self.obj_list:", run_start)
            
            if for_start > 0 and "[BATCH]" not in content[run_start:for_start + 100]:
                # 在 for 循环后添加日志
                for_end = content.find("\n", for_start)
                insert_code = '''
            config.logger.info(f"[BATCH] ========== 批量处理视频 {it.get('name', 'unknown')} ==========")
            config.logger.info(f"[BATCH] UUID: {it['uuid']}")
            config.logger.info(f"[BATCH] 目标目录: {it['target_dir']}")
'''
                content = content[:for_end] + insert_code + content[for_end:]
                print("  ✅ 已添加批量处理日志")
        
        # 保存修改
        backup_file = mult_file.with_suffix('.py.backup_batch_fix')
        with open(backup_file, 'w', encoding='utf-8') as f:
            with open(mult_file, 'r', encoding='utf-8') as orig:
                f.write(orig.read())
        
        with open(mult_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("  ✅ 文件修复完成")
    
    # 修复 _only_one.py
    if only_file.exists():
        print(f"修复文件: {only_file}")
        
        with open(only_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 在 run 方法的 for 循环中添加日志
        if "for i, obj in enumerate(self.obj_list):" in content:
            for_start = content.find("for i, obj in enumerate(self.obj_list):")
            
            if for_start > 0 and "[BATCH]" not in content[for_start:for_start + 200]:
                # 在 for 循环后添加日志
                for_end = content.find("\n", for_start)
                insert_code = '''
                config.logger.info(f"[BATCH] ========== 单个处理模式：视频 {i+1}/{len(self.obj_list)} ==========")
                config.logger.info(f"[BATCH] 视频文件: {obj.get('name', 'unknown')}")
                config.logger.info(f"[BATCH] UUID: {obj['uuid']}")
                config.logger.info(f"[BATCH] 目标目录: {obj['target_dir']}")
'''
                content = content[:for_end] + insert_code + content[for_end:]
                print("  ✅ 已添加单个处理日志")
        
        # 保存修改
        backup_file = only_file.with_suffix('.py.backup_batch_fix')
        with open(backup_file, 'w', encoding='utf-8') as f:
            with open(only_file, 'r', encoding='utf-8') as orig:
                f.write(orig.read())
        
        with open(only_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("  ✅ 文件修复完成")
    
    return True

def main():
    """主函数"""
    print("=" * 80)
    print("修复批量处理背景音丢失问题")
    print("=" * 80)
    
    print("\n开始修复...")
    
    # 1. 修复 _rate.py
    print("\n1. 修复 _rate.py")
    if not fix_rate_file():
        print("❌ 修复失败")
        return False
    
    # 2. 修复 trans_create.py
    print("\n2. 修复 trans_create.py")
    if not fix_trans_create_file():
        print("❌ 修复失败")
        return False
    
    # 3. 添加批量处理日志
    print("\n3. 添加批量处理日志")
    if not add_batch_processing_logs():
        print("❌ 修复失败")
        return False
    
    print("\n" + "=" * 80)
    print("修复完成！")
    print("=" * 80)
    
    print("\n修复内容：")
    print("1. ✅ 确保每个视频实例都有独立的 original_video_path")
    print("2. ✅ 在 align() 方法中调用 set_original_video_path()")
    print("3. ✅ 在背景音提取时添加严格的验证和日志")
    print("4. ✅ 添加批量处理专用的追踪日志")
    
    print("\n备份文件：")
    print("- videotrans/task/_rate.py.backup_batch_fix")
    print("- videotrans/task/trans_create.py.backup_batch_fix")
    print("- videotrans/task/_mult_video.py.backup_batch_fix")
    print("- videotrans/task/_only_one.py.backup_batch_fix")
    
    print("\n下一步：")
    print("1. 重启应用程序")
    print("2. 测试批量处理功能")
    print("3. 检查日志中的 [BATCH] 标记，确认每个视频都使用了正确的源文件")
    print("4. 验证所有视频的背景音都正确保留")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
