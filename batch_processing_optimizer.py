#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
批量处理优化模块
支持多文件并行处理，避免模型冲突
"""

import os
import sys
import time
import threading
import queue
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum

class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

@dataclass
class ProcessingTask:
    """处理任务数据类"""
    task_id: str
    video_path: str
    subtitle_path: Optional[str]
    output_path: str
    settings: Dict[str, Any]
    status: TaskStatus = TaskStatus.PENDING
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    error_message: Optional[str] = None
    progress: float = 0.0

class BatchProcessingOptimizer:
    """批量处理优化器"""
    
    def __init__(self, max_concurrent_tasks: int = 2):
        self.max_concurrent_tasks = max_concurrent_tasks
        self.task_queue = queue.Queue()
        self.running_tasks: Dict[str, ProcessingTask] = {}
        self.completed_tasks: Dict[str, ProcessingTask] = {}
        self.failed_tasks: Dict[str, ProcessingTask] = {}
        
        self.processing_threads: List[threading.Thread] = []
        self.stop_event = threading.Event()
        self.task_lock = threading.Lock()
        
        # 模型冲突检测
        self.model_usage_tracker: Dict[str, List[str]] = {}
        self.model_lock = threading.Lock()
        
        # 回调函数
        self.on_task_start: Optional[Callable[[ProcessingTask], None]] = None
        self.on_task_progress: Optional[Callable[[ProcessingTask], None]] = None
        self.on_task_complete: Optional[Callable[[ProcessingTask], None]] = None
        self.on_task_fail: Optional[Callable[[ProcessingTask], None]] = None
    
    def add_task(self, task: ProcessingTask) -> bool:
        """添加处理任务"""
        try:
            self.task_queue.put(task)
            print(f"[OK] 任务已添加: {task.task_id}")
            return True
        except Exception as e:
            print(f"[ERROR] 添加任务失败: {e}")
            return False
    
    def start_processing(self):
        """开始批量处理"""
        print(f"[START] 开始批量处理，最大并发数: {self.max_concurrent_tasks}")
        
        # 启动工作线程
        for i in range(self.max_concurrent_tasks):
            thread = threading.Thread(
                target=self._worker_thread,
                name=f"ProcessingWorker-{i}",
                daemon=True
            )
            thread.start()
            self.processing_threads.append(thread)
        
        # 启动监控线程
        monitor_thread = threading.Thread(
            target=self._monitor_thread,
            name="ProcessingMonitor",
            daemon=True
        )
        monitor_thread.start()
    
    def stop_processing(self):
        """停止批量处理"""
        print("🛑 停止批量处理...")
        self.stop_event.set()
        
        # 等待所有线程结束
        for thread in self.processing_threads:
            thread.join(timeout=5)
        
        print("[OK] 批量处理已停止")
    
    def _worker_thread(self):
        """工作线程函数"""
        while not self.stop_event.is_set():
            try:
                # 获取任务，超时1秒
                task = self.task_queue.get(timeout=1)
                
                # 检查模型冲突
                if self._check_model_conflict(task):
                    print(f"[WARN] 任务 {task.task_id} 检测到模型冲突，暂停处理")
                    task.status = TaskStatus.PAUSED
                    self.task_queue.put(task)  # 重新放回队列
                    time.sleep(2)  # 等待2秒后重试
                    continue
                
                # 开始处理任务
                self._process_task(task)
                
            except queue.Empty:
                # 队列为空，继续等待
                continue
            except Exception as e:
                print(f"[ERROR] 工作线程异常: {e}")
    
    def _monitor_thread(self):
        """监控线程函数"""
        while not self.stop_event.is_set():
            try:
                with self.task_lock:
                    # 检查运行中的任务
                    for task_id, task in list(self.running_tasks.items()):
                        # 检查任务是否超时
                        if task.start_time and time.time() - task.start_time > 3600:  # 1小时超时
                            print(f"[TIME] 任务 {task_id} 超时")
                            task.status = TaskStatus.FAILED
                            task.error_message = "任务处理超时"
                            self._move_task_to_failed(task)
                    
                    # 清理已完成的模型使用记录
                    self._cleanup_model_usage()
                
                time.sleep(10)  # 每10秒检查一次
                
            except Exception as e:
                print(f"[ERROR] 监控线程异常: {e}")
    
    def _check_model_conflict(self, task: ProcessingTask) -> bool:
        """检查模型冲突"""
        with self.model_lock:
            # 获取任务使用的模型
            task_models = self._get_task_models(task)
            
            # 检查是否有冲突
            for model in task_models:
                if model in self.model_usage_tracker:
                    running_tasks = self.model_usage_tracker[model]
                    if len(running_tasks) >= 1:  # 同一模型只能有一个任务使用
                        print(f"[WARN] 模型 {model} 正在被任务 {running_tasks[0]} 使用")
                        return True
            
            return False
    
    def _get_task_models(self, task: ProcessingTask) -> List[str]:
        """获取任务使用的模型列表"""
        models = []
        
        # 根据设置确定使用的模型
        settings = task.settings
        
        # 识别模型
        recognition_model = settings.get('recognition_model', '')
        if recognition_model:
            models.append(f"recognition_{recognition_model}")
        
        # 翻译模型
        translation_model = settings.get('translation_model', '')
        if translation_model:
            models.append(f"translation_{translation_model}")
        
        # TTS模型
        tts_model = settings.get('tts_model', '')
        if tts_model:
            models.append(f"tts_{tts_model}")
        
        return models
    
    def _process_task(self, task: ProcessingTask):
        """处理单个任务"""
        try:
            # 更新任务状态
            task.status = TaskStatus.RUNNING
            task.start_time = time.time()
            
            with self.task_lock:
                self.running_tasks[task.task_id] = task
            
            # 注册模型使用
            self._register_model_usage(task)
            
            # 调用开始回调
            if self.on_task_start:
                self.on_task_start(task)
            
            print(f"[CINEMA] 开始处理任务: {task.task_id}")
            
            # 执行实际的处理逻辑
            success = self._execute_task_processing(task)
            
            if success:
                # 任务成功
                task.status = TaskStatus.COMPLETED
                task.end_time = time.time()
                
                with self.task_lock:
                    self.completed_tasks[task.task_id] = task
                    if task.task_id in self.running_tasks:
                        del self.running_tasks[task.task_id]
                
                # 调用完成回调
                if self.on_task_complete:
                    self.on_task_complete(task)
                
                print(f"[OK] 任务完成: {task.task_id}")
            else:
                # 任务失败
                self._move_task_to_failed(task)
        
        except Exception as e:
            # 任务异常
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.end_time = time.time()
            
            self._move_task_to_failed(task)
            print(f"[ERROR] 任务失败: {task.task_id}, 错误: {e}")
        
        finally:
            # 清理模型使用记录
            self._unregister_model_usage(task)
    
    def _execute_task_processing(self, task: ProcessingTask) -> bool:
        """执行任务处理逻辑"""
        try:
            # 这里应该调用实际的处理函数
            # 为了演示，我们模拟处理过程
            
            # 模拟处理进度
            for i in range(10):
                if self.stop_event.is_set():
                    return False
                
                task.progress = (i + 1) * 10
                
                # 调用进度回调
                if self.on_task_progress:
                    self.on_task_progress(task)
                
                time.sleep(1)  # 模拟处理时间
            
            return True
            
        except Exception as e:
            task.error_message = str(e)
            return False
    
    def _register_model_usage(self, task: ProcessingTask):
        """注册模型使用"""
        with self.model_lock:
            models = self._get_task_models(task)
            for model in models:
                if model not in self.model_usage_tracker:
                    self.model_usage_tracker[model] = []
                self.model_usage_tracker[model].append(task.task_id)
    
    def _unregister_model_usage(self, task: ProcessingTask):
        """注销模型使用"""
        with self.model_lock:
            models = self._get_task_models(task)
            for model in models:
                if model in self.model_usage_tracker:
                    if task.task_id in self.model_usage_tracker[model]:
                        self.model_usage_tracker[model].remove(task.task_id)
    
    def _cleanup_model_usage(self):
        """清理模型使用记录"""
        with self.model_lock:
            for model in list(self.model_usage_tracker.keys()):
                # 移除已完成的任务
                self.model_usage_tracker[model] = [
                    task_id for task_id in self.model_usage_tracker[model]
                    if task_id in self.running_tasks
                ]
                
                # 如果模型没有使用中的任务，删除记录
                if not self.model_usage_tracker[model]:
                    del self.model_usage_tracker[model]
    
    def _move_task_to_failed(self, task: ProcessingTask):
        """将任务移动到失败列表"""
        with self.task_lock:
            self.failed_tasks[task.task_id] = task
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
        
        # 调用失败回调
        if self.on_task_fail:
            self.on_task_fail(task)
    
    def get_status_summary(self) -> Dict[str, Any]:
        """获取状态摘要"""
        with self.task_lock:
            return {
                'pending': self.task_queue.qsize(),
                'running': len(self.running_tasks),
                'completed': len(self.completed_tasks),
                'failed': len(self.failed_tasks),
                'total': self.task_queue.qsize() + len(self.running_tasks) + 
                        len(self.completed_tasks) + len(self.failed_tasks)
            }
    
    def pause_task(self, task_id: str) -> bool:
        """暂停任务"""
        with self.task_lock:
            if task_id in self.running_tasks:
                task = self.running_tasks[task_id]
                task.status = TaskStatus.PAUSED
                # 重新放回队列
                self.task_queue.put(task)
                del self.running_tasks[task_id]
                return True
        return False
    
    def resume_task(self, task_id: str) -> bool:
        """恢复任务"""
        # 任务会自动从队列中重新开始
        return True

# 使用示例
def create_sample_task(task_id: str, video_path: str, settings: Dict) -> ProcessingTask:
    """创建示例任务"""
    return ProcessingTask(
        task_id=task_id,
        video_path=video_path,
        subtitle_path=None,
        output_path=f"output/{task_id}.mp4",
        settings=settings
    )

def on_task_start(task: ProcessingTask):
    """任务开始回调"""
    print(f"[CINEMA] 任务开始: {task.task_id}")

def on_task_progress(task: ProcessingTask):
    """任务进度回调"""
    print(f"[STATS] 任务进度: {task.task_id} - {task.progress}%")

def on_task_complete(task: ProcessingTask):
    """任务完成回调"""
    print(f"[OK] 任务完成: {task.task_id}")

def on_task_fail(task: ProcessingTask):
    """任务失败回调"""
    print(f"[ERROR] 任务失败: {task.task_id} - {task.error_message}")

if __name__ == "__main__":
    # 测试批量处理优化器
    print("🧪 测试批量处理优化器...")
    
    optimizer = BatchProcessingOptimizer(max_concurrent_tasks=2)
    
    # 设置回调函数
    optimizer.on_task_start = on_task_start
    optimizer.on_task_progress = on_task_progress
    optimizer.on_task_complete = on_task_complete
    optimizer.on_task_fail = on_task_fail
    
    # 添加测试任务
    test_settings = {
        'recognition_model': 'whisper-large-v3',
        'translation_model': 'google',
        'tts_model': 'edge-tts'
    }
    
    for i in range(5):
        task = create_sample_task(f"test_task_{i}", f"video_{i}.mp4", test_settings)
        optimizer.add_task(task)
    
    # 开始处理
    optimizer.start_processing()
    
    # 等待一段时间
    time.sleep(30)
    
    # 停止处理
    optimizer.stop_processing()
    
    # 打印状态摘要
    summary = optimizer.get_status_summary()
    print(f"�� 处理摘要: {summary}")
