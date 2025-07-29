#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
异步批量处理器 - 流水线式处理优化
让配音阶段和后续处理错开，提升批量处理速度
"""

import os
import sys
import time
import threading
import queue
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from videotrans.configure import config


class TaskStage(Enum):
    """任务处理阶段"""
    PENDING = "pending"          # 等待中
    RECOGNITION = "recognition"  # 语音识别
    TRANSLATION = "translation"  # 翻译
    TTS = "tts"                 # 配音生成
    ALIGNMENT = "alignment"      # 调速对齐
    COMPOSITION = "composition"  # 视频合成
    COMPLETED = "completed"      # 完成
    FAILED = "failed"           # 失败


@dataclass
class ProcessingTask:
    """处理任务数据结构"""
    task_id: str
    task_name: str
    video_path: str
    subtitle_path: Optional[str]
    output_path: str
    settings: Dict[str, Any]
    
    # 状态管理
    current_stage: TaskStage = TaskStage.PENDING
    start_time: Optional[float] = None
    stage_start_time: Optional[float] = None
    completion_time: Optional[float] = None
    error_message: Optional[str] = None
    
    # 阶段数据存储
    stage_results: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.stage_results is None:
            self.stage_results = {}


class AsyncBatchProcessor:
    """
    [START] 异步批量处理器 - 流水线优化版
    
    核心思想：
    1. 配音完成后立即开始下一个视频的配音
    2. 当前视频在后台继续处理（调速、合成）
    3. 多阶段并行处理，最大化资源利用
    """
    
    def __init__(self, max_concurrent_tts: int = 1, max_concurrent_processing: int = 2):
        """
        初始化异步处理器
        
        Args:
            max_concurrent_tts: 最大并发TTS任务数（通常为1，避免冲突）
            max_concurrent_processing: 最大并发后处理任务数
        """
        self.max_concurrent_tts = max_concurrent_tts
        self.max_concurrent_processing = max_concurrent_processing
        
        # 任务队列（按阶段分类）
        self.pending_tasks = queue.Queue()           # 等待处理的任务
        self.tts_queue = queue.Queue()              # 等待TTS的任务
        self.post_processing_queue = queue.Queue()   # 等待后处理的任务
        
        # 活跃任务跟踪
        self.active_tts_tasks: Dict[str, ProcessingTask] = {}
        self.active_processing_tasks: Dict[str, ProcessingTask] = {}
        self.completed_tasks: Dict[str, ProcessingTask] = {}
        self.failed_tasks: Dict[str, ProcessingTask] = {}
        
        # 线程管理
        self.tts_threads: List[threading.Thread] = []
        self.processing_threads: List[threading.Thread] = []
        self.coordinator_thread: Optional[threading.Thread] = None
        
        # 控制标志
        self.is_running = False
        self.stop_event = threading.Event()
        
        # 锁
        self.tasks_lock = threading.Lock()
        
        # 回调函数
        self.on_task_start: Optional[Callable[[ProcessingTask], None]] = None
        self.on_task_stage_change: Optional[Callable[[ProcessingTask, TaskStage], None]] = None
        self.on_task_complete: Optional[Callable[[ProcessingTask], None]] = None
        self.on_task_failed: Optional[Callable[[ProcessingTask], None]] = None
        self.on_batch_complete: Optional[Callable[[], None]] = None
        self.on_progress_update: Optional[Callable[[str], None]] = None
    
    def add_task(self, task: ProcessingTask) -> bool:
        """添加处理任务"""
        try:
            self.pending_tasks.put(task)
            self.log(f"[OK] 任务已添加到队列: {task.task_name}")
            return True
        except Exception as e:
            self.log(f"[ERROR] 添加任务失败: {e}")
            return False
    
    def start_processing(self) -> bool:
        """开始批量处理"""
        if self.is_running:
            self.log("[WARN] 处理器已在运行中")
            return False
        
        self.is_running = True
        self.stop_event.clear()
        
        # 启动TTS处理线程
        for i in range(self.max_concurrent_tts):
            thread = threading.Thread(
                target=self._tts_worker,
                name=f"TTS-Worker-{i+1}",
                daemon=True
            )
            thread.start()
            self.tts_threads.append(thread)
        
        # 启动后处理线程
        for i in range(self.max_concurrent_processing):
            thread = threading.Thread(
                target=self._post_processing_worker,
                name=f"PostProcess-Worker-{i+1}",
                daemon=True
            )
            thread.start()
            self.processing_threads.append(thread)
        
        # 启动任务协调器
        self.coordinator_thread = threading.Thread(
            target=self._task_coordinator,
            name="Task-Coordinator",
            daemon=True
        )
        self.coordinator_thread.start()
        
        self.log(f"[START] 异步批量处理器已启动 (TTS: {self.max_concurrent_tts}, 后处理: {self.max_concurrent_processing})")
        return True
    
    def stop_processing(self):
        """停止处理"""
        self.log("🛑 正在停止异步批量处理器...")
        self.is_running = False
        self.stop_event.set()
        
        # 等待所有线程结束
        for thread in self.tts_threads + self.processing_threads:
            if thread.is_alive():
                thread.join(timeout=5)
        
        if self.coordinator_thread and self.coordinator_thread.is_alive():
            self.coordinator_thread.join(timeout=5)
        
        self.log("[OK] 异步批量处理器已停止")
    
    def _task_coordinator(self):
        """任务协调器 - 管理任务在不同阶段间的流转"""
        while self.is_running and not self.stop_event.is_set():
            try:
                # 从等待队列获取新任务
                try:
                    task = self.pending_tasks.get(timeout=1)
                    self._prepare_task_for_tts(task)
                    self.tts_queue.put(task)
                    self.log(f"📋 任务转入TTS队列: {task.task_name}")
                except queue.Empty:
                    pass
                
                # 检查是否所有任务都完成
                if self._check_all_tasks_completed():
                    self.log("[SUCCESS] 所有任务已完成")
                    if self.on_batch_complete:
                        self.on_batch_complete()
                    break
                
            except Exception as e:
                self.log(f"[ERROR] 任务协调器异常: {e}")
                
            time.sleep(0.5)
    
    def _tts_worker(self):
        """TTS工作线程 - 处理配音生成"""
        thread_name = threading.current_thread().name
        self.log(f"[MICROPHONE] {thread_name} 已启动")
        
        while self.is_running and not self.stop_event.is_set():
            try:
                # 获取TTS任务
                try:
                    task = self.tts_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                self.log(f"[MICROPHONE] [{thread_name}] 开始处理TTS: {task.task_name}")
                
                # 更新任务状态
                with self.tasks_lock:
                    self.active_tts_tasks[task.task_id] = task
                
                self._update_task_stage(task, TaskStage.TTS)
                
                # 执行TTS处理（识别、翻译、配音）
                success = self._execute_tts_stage(task)
                
                if success:
                    self.log(f"[OK] [{thread_name}] TTS完成: {task.task_name}")
                    # [HOT] 关键：TTS完成后立即转入后处理队列
                    self.post_processing_queue.put(task)
                else:
                    self.log(f"[ERROR] [{thread_name}] TTS失败: {task.task_name}")
                    self._move_task_to_failed(task)
                
                # 从活跃任务中移除
                with self.tasks_lock:
                    if task.task_id in self.active_tts_tasks:
                        del self.active_tts_tasks[task.task_id]
                
            except Exception as e:
                self.log(f"[ERROR] {thread_name} 异常: {e}")
    
    def _post_processing_worker(self):
        """后处理工作线程 - 处理调速和合成"""
        thread_name = threading.current_thread().name
        self.log(f"[CINEMA] {thread_name} 已启动")
        
        while self.is_running and not self.stop_event.is_set():
            try:
                # 获取后处理任务
                try:
                    task = self.post_processing_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                self.log(f"[CINEMA] [{thread_name}] 开始后处理: {task.task_name}")
                
                # 更新任务状态
                with self.tasks_lock:
                    self.active_processing_tasks[task.task_id] = task
                
                # 执行后处理（调速对齐 + 视频合成）
                success = self._execute_post_processing_stage(task)
                
                if success:
                    self.log(f"[SUCCESS] [{thread_name}] 任务完成: {task.task_name}")
                    self._move_task_to_completed(task)
                else:
                    self.log(f"[ERROR] [{thread_name}] 后处理失败: {task.task_name}")
                    self._move_task_to_failed(task)
                
                # 从活跃任务中移除
                with self.tasks_lock:
                    if task.task_id in self.active_processing_tasks:
                        del self.active_processing_tasks[task.task_id]
                
            except Exception as e:
                self.log(f"[ERROR] {thread_name} 异常: {e}")
    
    def _prepare_task_for_tts(self, task: ProcessingTask):
        """准备任务进行TTS处理"""
        task.start_time = time.time()
        task.stage_start_time = time.time()
    
    def _execute_tts_stage(self, task: ProcessingTask) -> bool:
        """执行TTS阶段（识别、翻译、配音）"""
        try:
            # 这里调用实际的TTS处理逻辑
            # 需要根据您的实际实现进行适配
            from videotrans.task.trans_create import TransCreate
            
            # 创建处理配置
            cfg = self._create_task_config(task)
            
            # 创建处理对象
            processor = TransCreate(cfg)
            
            # 执行到TTS完成为止的所有步骤
            success = processor.run_until_tts_complete()
            
            if success:
                # 保存TTS阶段的结果
                task.stage_results['tts_complete'] = True
                task.stage_results['tts_files'] = processor.get_tts_files()
                return True
            else:
                task.error_message = "TTS阶段处理失败"
                return False
                
        except Exception as e:
            task.error_message = f"TTS阶段异常: {str(e)}"
            self.log(f"[ERROR] TTS阶段异常: {e}")
            return False
    
    def _execute_post_processing_stage(self, task: ProcessingTask) -> bool:
        """执行后处理阶段（调速对齐 + 视频合成）"""
        try:
            self._update_task_stage(task, TaskStage.ALIGNMENT)
            
            # 从TTS阶段获取数据
            if 'tts_complete' not in task.stage_results:
                task.error_message = "缺少TTS阶段数据"
                return False
            
            # 这里调用实际的后处理逻辑
            from videotrans.task.trans_create import TransCreate
            
            # 创建处理配置
            cfg = self._create_task_config(task)
            
            # 创建处理对象
            processor = TransCreate(cfg)
            
            # 恢复TTS阶段的状态
            processor.restore_from_tts_stage(task.stage_results)
            
            # 执行后处理步骤
            success = processor.run_post_processing()
            
            if success:
                self._update_task_stage(task, TaskStage.COMPLETED)
                return True
            else:
                task.error_message = "后处理阶段失败"
                return False
                
        except Exception as e:
            task.error_message = f"后处理阶段异常: {str(e)}"
            self.log(f"[ERROR] 后处理阶段异常: {e}")
            return False
    
    def _create_task_config(self, task: ProcessingTask) -> Dict[str, Any]:
        """创建任务配置"""
        return {
            'source_mp4': task.video_path,
            'target_dir': os.path.dirname(task.output_path),
            'source_language': task.settings.get('source_language', 'zh'),
            'target_language': task.settings.get('target_language', 'en'),
            **task.settings
        }
    
    def _update_task_stage(self, task: ProcessingTask, stage: TaskStage):
        """更新任务阶段"""
        task.current_stage = stage
        task.stage_start_time = time.time()
        
        if self.on_task_stage_change:
            self.on_task_stage_change(task, stage)
    
    def _move_task_to_completed(self, task: ProcessingTask):
        """将任务移动到完成列表"""
        task.completion_time = time.time()
        task.current_stage = TaskStage.COMPLETED
        
        with self.tasks_lock:
            self.completed_tasks[task.task_id] = task
        
        if self.on_task_complete:
            self.on_task_complete(task)
    
    def _move_task_to_failed(self, task: ProcessingTask):
        """将任务移动到失败列表"""
        task.completion_time = time.time()
        task.current_stage = TaskStage.FAILED
        
        with self.tasks_lock:
            self.failed_tasks[task.task_id] = task
        
        if self.on_task_failed:
            self.on_task_failed(task)
    
    def _check_all_tasks_completed(self) -> bool:
        """检查是否所有任务都已完成"""
        with self.tasks_lock:
            active_count = len(self.active_tts_tasks) + len(self.active_processing_tasks)
            queue_count = self.pending_tasks.qsize() + self.tts_queue.qsize() + self.post_processing_queue.qsize()
            
            return active_count == 0 and queue_count == 0
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取处理统计信息"""
        with self.tasks_lock:
            return {
                'total_tasks': len(self.completed_tasks) + len(self.failed_tasks) + len(self.active_tts_tasks) + len(self.active_processing_tasks),
                'completed_tasks': len(self.completed_tasks),
                'failed_tasks': len(self.failed_tasks),
                'active_tts_tasks': len(self.active_tts_tasks),
                'active_processing_tasks': len(self.active_processing_tasks),
                'pending_tts': self.tts_queue.qsize(),
                'pending_processing': self.post_processing_queue.qsize()
            }
    
    def log(self, message: str):
        """记录日志"""
        timestamp = time.strftime('%H:%M:%S')
        log_msg = f"[AsyncBatch] {timestamp} {message}"
        print(log_msg)
        
        if self.on_progress_update:
            self.on_progress_update(log_msg)
        
        if hasattr(config, 'logger') and config.logger:
            config.logger.info(message) 