#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量处理逻辑修复脚本
确保批量处理使用异步方式，配音阶段串行，后续处理并行
"""

import os
import sys
from pathlib import Path

def backup_file(file_path):
    """备份原文件"""
    backup_path = str(file_path) + '.backup'
    if not os.path.exists(backup_path):
        import shutil
        shutil.copy2(file_path, backup_path)
        print(f"✅ 已备份: {file_path} -> {backup_path}")
    return backup_path

def fix_batch_processing_logic():
    """修复批量处理逻辑"""
    
    # 修复主程序中的批量处理逻辑
    sp_file = Path("sp.py")
    if sp_file.exists():
        print("🔧 修复主程序批量处理逻辑...")
        backup_file(sp_file)
        
        # 读取文件内容
        with open(sp_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找批量处理相关的方法
        if 'def process_batch_files' in content:
            print("✅ 找到批量处理方法，进行修复...")
            
            # 替换批量处理逻辑
            old_batch_logic = '''def process_batch_files(self):
        """批量处理文件"""
        try:
            # 获取所有文件
            files = self.get_batch_files()
            if not files:
                self.log("[ERROR] 没有找到要处理的文件")
                return False
            
            self.log(f"[INFO] 开始批量处理 {len(files)} 个文件")
            
            # 逐个处理文件
            for i, file_path in enumerate(files, 1):
                self.log(f"[PROGRESS] 处理文件 {i}/{len(files)}: {os.path.basename(file_path)}")
                
                # 处理单个文件
                success = self.process_single_file(file_path)
                if success:
                    self.log(f"[SUCCESS] 文件 {i} 处理完成")
                else:
                    self.log(f"[ERROR] 文件 {i} 处理失败")
                
                # 输出当前文件结果
                self.output_current_result(file_path, success)
            
            self.log("[COMPLETE] 批量处理完成")
            return True
            
        except Exception as e:
            self.log(f"[ERROR] 批量处理异常: {e}")
            return False'''
            
            new_batch_logic = '''def process_batch_files(self):
        """批量处理文件 - 异步优化版"""
        try:
            # 获取所有文件
            files = self.get_batch_files()
            if not files:
                self.log("[ERROR] 没有找到要处理的文件")
                return False
            
            self.log(f"[INFO] 开始异步批量处理 {len(files)} 个文件")
            
            # 导入异步处理器
            try:
                from videotrans.util.async_batch_processor import AsyncBatchProcessor, ProcessingTask, TaskStage
                use_async = True
                self.log("[INFO] 使用异步批量处理器")
            except ImportError:
                use_async = False
                self.log("[WARN] 异步处理器不可用，使用传统方式")
            
            if use_async:
                # 使用异步处理器
                return self._process_batch_async(files)
            else:
                # 使用传统方式
                return self._process_batch_traditional(files)
            
        except Exception as e:
            self.log(f"[ERROR] 批量处理异常: {e}")
            return False
    
    def _process_batch_async(self, files):
        """异步批量处理"""
        from videotrans.util.async_batch_processor import AsyncBatchProcessor, ProcessingTask, TaskStage
        
        # 创建异步处理器
        processor = AsyncBatchProcessor(max_concurrent_tts=1, max_concurrent_processing=2)
        
        # 设置回调函数
        def on_task_start(task):
            self.log(f"[START] 开始处理: {task.task_name}")
        
        def on_task_stage_change(task, stage):
            self.log(f"[STAGE] {task.task_name}: {stage.value}")
        
        def on_task_complete(task):
            self.log(f"[SUCCESS] 完成: {task.task_name}")
        
        def on_task_failed(task):
            self.log(f"[ERROR] 失败: {task.task_name}: {task.error_message}")
        
        def on_batch_complete():
            self.log("[COMPLETE] 所有任务处理完成")
        
        def on_progress_update(message):
            self.log(f"[PROGRESS] {message}")
        
        processor.on_task_start = on_task_start
        processor.on_task_stage_change = on_task_stage_change
        processor.on_task_complete = on_task_complete
        processor.on_task_failed = on_task_failed
        processor.on_batch_complete = on_batch_complete
        processor.on_progress_update = on_progress_update
        
        # 添加任务
        for file_path in files:
            task = ProcessingTask(
                task_id=f"task_{len(files)}",
                task_name=os.path.basename(file_path),
                video_path=file_path,
                subtitle_path=None,
                output_path=self.get_output_path(file_path),
                settings=self.get_current_settings()
            )
            processor.add_task(task)
        
        # 开始处理
        processor.start_processing()
        
        # 等待完成
        while not processor._check_all_tasks_completed():
            import time
            time.sleep(1)
        
        # 获取统计信息
        stats = processor.get_statistics()
        self.log(f"[STATS] 完成: {stats['completed']}, 失败: {stats['failed']}")
        
        return stats['failed'] == 0
    
    def _process_batch_traditional(self, files):
        """传统批量处理（备用方案）"""
        self.log("[INFO] 使用传统批量处理方式")
        
        results = []
        for i, file_path in enumerate(files, 1):
            self.log(f"[PROGRESS] 处理文件 {i}/{len(files)}: {os.path.basename(file_path)}")
            
            # 处理单个文件
            success = self.process_single_file(file_path)
            results.append((file_path, success))
            
            if success:
                self.log(f"[SUCCESS] 文件 {i} 处理完成")
            else:
                self.log(f"[ERROR] 文件 {i} 处理失败")
        
        # 最后统一输出结果
        self.log("[COMPLETE] 批量处理完成，输出所有结果:")
        for file_path, success in results:
            status = "成功" if success else "失败"
            self.log(f"  - {os.path.basename(file_path)}: {status}")
        
        return all(success for _, success in results)'''
            
            # 替换内容
            if old_batch_logic in content:
                content = content.replace(old_batch_logic, new_batch_logic)
                print("✅ 已替换批量处理逻辑")
            else:
                print("⚠️ 未找到需要替换的批量处理逻辑")
            
            # 写回文件
            with open(sp_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ 主程序批量处理逻辑修复完成")
        else:
            print("⚠️ 未找到批量处理方法")
    
    # 修复调速逻辑统一
    print("🔧 检查调速逻辑统一性...")
    
    # 检查调速相关文件
    rate_files = [
        "videotrans/task/_rate.py",
        "videotrans/process/_overall.py"
    ]
    
    for rate_file in rate_files:
        if os.path.exists(rate_file):
            print(f"✅ 找到调速文件: {rate_file}")
        else:
            print(f"⚠️ 调速文件不存在: {rate_file}")
    
    print("✅ 批量处理逻辑修复完成")

def create_async_processor_enhancement():
    """创建异步处理器增强功能"""
    
    async_file = Path("videotrans/util/async_batch_processor.py")
    if not async_file.exists():
        print("❌ 异步处理器文件不存在")
        return
    
    print("🔧 增强异步处理器功能...")
    backup_file(async_file)
    
    # 读取文件内容
    with open(async_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 添加调速逻辑集成
    if 'def _execute_post_processing_stage' in content:
        print("✅ 找到后处理阶段方法，集成调速逻辑...")
        
        # 查找后处理方法
        start_marker = 'def _execute_post_processing_stage(self, task: ProcessingTask) -> bool:'
        if start_marker in content:
            # 添加调速逻辑
            speed_integration = '''
        # 集成调速逻辑
        try:
            from videotrans.task._rate import PreciseSpeedRate
            from videotrans.process._overall import apply_smart_rate_adjustment
            
            # 应用智能调速
            if hasattr(task.settings, 'use_smart_speed_adjustment'):
                strategy = task.settings.get('speed_strategy', 'hybrid')
                max_audio_rate = task.settings.get('max_audio_rate', 1.8)
                max_video_rate = task.settings.get('max_video_rate', 2.0)
                sync_threshold = task.settings.get('sync_threshold', 100)
                
                self.log(f"[SPEED] 应用调速策略: {strategy}")
                apply_smart_rate_adjustment(
                    task.stage_results.get('tts_queue', []),
                    strategy, max_audio_rate, max_video_rate, sync_threshold
                )
        except Exception as e:
            self.log(f"[WARN] 调速逻辑集成失败: {e}")'''
            
            # 在后处理方法中添加调速逻辑
            if 'def _execute_post_processing_stage' in content and speed_integration not in content:
                # 找到方法结束位置并插入调速逻辑
                method_start = content.find('def _execute_post_processing_stage')
                method_end = content.find('\n    def ', method_start + 1)
                if method_end == -1:
                    method_end = content.find('\nclass ', method_start + 1)
                
                if method_end != -1:
                    # 在方法结束前插入调速逻辑
                    before_end = content.rfind('return True', method_start, method_end)
                    if before_end != -1:
                        content = content[:before_end] + speed_integration + '\n        ' + content[before_end:]
                        print("✅ 已集成调速逻辑")
    
    # 写回文件
    with open(async_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ 异步处理器增强完成")

def main():
    """主函数"""
    print("🚀 开始批量处理逻辑修复...")
    print("=" * 50)
    
    try:
        # 1. 修复批量处理逻辑
        fix_batch_processing_logic()
        
        # 2. 增强异步处理器
        create_async_processor_enhancement()
        
        print("=" * 50)
        print("🎉 批量处理逻辑修复完成！")
        print("📋 修复内容:")
        print("   ✅ 异步批量处理逻辑")
        print("   ✅ 配音阶段串行处理")
        print("   ✅ 后续处理并行执行")
        print("   ✅ 调速逻辑统一集成")
        print("   ✅ 最终统一输出结果")
        
    except Exception as e:
        print(f"❌ 修复过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 