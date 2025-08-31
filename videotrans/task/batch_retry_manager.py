#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量处理重试管理器
实现批量处理特有的重试逻辑：失败任务挂起，最后统一重试
"""

import time
import logging
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRY_PENDING = "retry_pending"
    RETRY_RUNNING = "retry_running"
    FINAL_FAILED = "final_failed"

@dataclass
class BatchTask:
    """批量任务"""
    task_id: str
    task_name: str
    video_path: str
    subtitle_path: str
    output_path: str
    settings: Dict[str, Any]
    status: TaskStatus = TaskStatus.PENDING
    error_message: str = ""
    retry_count: int = 0
    max_retries: int = 2
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    processing_time: Optional[float] = None

class BatchRetryManager:
    """批量处理重试管理器"""
    
    def __init__(self, max_retries: int = 2, retry_delay: float = 5.0):
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.tasks: List[BatchTask] = []
        self.completed_tasks: List[BatchTask] = []
        self.failed_tasks: List[BatchTask] = []
        self.retry_tasks: List[BatchTask] = []
        
        # 回调函数
        self.on_task_start: Optional[Callable[[BatchTask], None]] = None
        self.on_task_complete: Optional[Callable[[BatchTask], None]] = None
        self.on_task_fail: Optional[Callable[[BatchTask], None]] = None
        self.on_progress_update: Optional[Callable[[str], None]] = None
        
        # 统计信息
        self.total_tasks = 0
        self.completed_count = 0
        self.failed_count = 0
        self.retry_count = 0
    
    def add_task(self, task_id: str, task_name: str, video_path: str, 
                 subtitle_path: str, output_path: str, settings: Dict[str, Any]) -> BatchTask:
        """添加任务"""
        task = BatchTask(
            task_id=task_id,
            task_name=task_name,
            video_path=video_path,
            subtitle_path=subtitle_path,
            output_path=output_path,
            settings=settings,
            max_retries=self.max_retries
        )
        self.tasks.append(task)
        self.total_tasks += 1
        return task
    
    def start_task(self, task: BatchTask) -> None:
        """开始任务"""
        task.status = TaskStatus.RUNNING
        task.start_time = time.time()
        
        if self.on_task_start:
            self.on_task_start(task)
        
        if self.on_progress_update:
            self.on_progress_update(f"🔄 开始处理: {task.task_name}")
    
    def complete_task(self, task: BatchTask) -> None:
        """完成任务"""
        task.status = TaskStatus.COMPLETED
        task.end_time = time.time()
        task.processing_time = task.end_time - task.start_time
        
        self.completed_tasks.append(task)
        self.completed_count += 1
        
        if self.on_task_complete:
            self.on_task_complete(task)
        
        if self.on_progress_update:
            self.on_progress_update(f"✅ 任务完成: {task.task_name}")
    
    def fail_task(self, task: BatchTask, error_message: str) -> None:
        """任务失败"""
        task.status = TaskStatus.FAILED
        task.end_time = time.time()
        task.processing_time = task.end_time - task.start_time
        task.error_message = error_message
        
        # 检查是否需要重试
        if task.retry_count < task.max_retries:
            task.status = TaskStatus.RETRY_PENDING
            task.retry_count += 1
            self.retry_tasks.append(task)
            
            if self.on_progress_update:
                self.on_progress_update(f"⚠️ 任务失败，等待重试: {task.task_name} (第{task.retry_count}次)")
        else:
            task.status = TaskStatus.FINAL_FAILED
            self.failed_tasks.append(task)
            self.failed_count += 1
            
            if self.on_task_fail:
                self.on_task_fail(task)
            
            if self.on_progress_update:
                self.on_progress_update(f"❌ 任务最终失败: {task.task_name}")
    
    def get_pending_tasks(self) -> List[BatchTask]:
        """获取待处理任务"""
        return [task for task in self.tasks if task.status == TaskStatus.PENDING]
    
    def get_retry_tasks(self) -> List[BatchTask]:
        """获取重试任务"""
        return [task for task in self.retry_tasks if task.status == TaskStatus.RETRY_PENDING]
    
    def start_retry_phase(self) -> bool:
        """开始重试阶段"""
        retry_tasks = self.get_retry_tasks()
        if not retry_tasks:
            return False
        
        if self.on_progress_update:
            self.on_progress_update(f"🔄 开始重试阶段: {len(retry_tasks)}个失败任务")
        
        # 重置重试任务状态
        for task in retry_tasks:
            task.status = TaskStatus.RETRY_PENDING
            task.start_time = None
            task.end_time = None
            task.processing_time = None
        
        return True
    
    def start_retry_task(self, task: BatchTask) -> None:
        """开始重试任务"""
        task.status = TaskStatus.RETRY_RUNNING
        task.start_time = time.time()
        
        if self.on_task_start:
            self.on_task_start(task)
        
        if self.on_progress_update:
            self.on_progress_update(f"🔄 重试处理: {task.task_name} (第{task.retry_count}次)")
    
    def complete_retry_task(self, task: BatchTask) -> None:
        """完成重试任务"""
        task.status = TaskStatus.COMPLETED
        task.end_time = time.time()
        task.processing_time = task.end_time - task.start_time
        
        # 从重试列表中移除
        if task in self.retry_tasks:
            self.retry_tasks.remove(task)
        
        self.completed_tasks.append(task)
        self.completed_count += 1
        self.retry_count += 1
        
        if self.on_task_complete:
            self.on_task_complete(task)
        
        if self.on_progress_update:
            self.on_progress_update(f"✅ 重试成功: {task.task_name}")
    
    def fail_retry_task(self, task: BatchTask, error_message: str) -> None:
        """重试任务失败"""
        task.end_time = time.time()
        task.processing_time = task.end_time - task.start_time
        task.error_message = error_message
        
        # 检查是否还有重试机会
        if task.retry_count < task.max_retries:
            task.status = TaskStatus.RETRY_PENDING
            task.retry_count += 1
            
            if self.on_progress_update:
                self.on_progress_update(f"⚠️ 重试失败，等待再次重试: {task.task_name} (第{task.retry_count}次)")
        else:
            task.status = TaskStatus.FINAL_FAILED
            
            # 从重试列表中移除
            if task in self.retry_tasks:
                self.retry_tasks.remove(task)
            
            self.failed_tasks.append(task)
            self.failed_count += 1
            
            if self.on_task_fail:
                self.on_task_fail(task)
            
            if self.on_progress_update:
                self.on_progress_update(f"❌ 重试最终失败: {task.task_name}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_processing_time = sum(
            task.processing_time or 0 
            for task in self.completed_tasks + self.failed_tasks
        )
        
        return {
            'total_tasks': self.total_tasks,
            'completed_tasks': self.completed_count,
            'failed_tasks': self.failed_count,
            'retry_tasks': len(self.retry_tasks),
            'success_rate': (self.completed_count / self.total_tasks * 100) if self.total_tasks > 0 else 0,
            'total_processing_time': total_processing_time,
            'average_processing_time': total_processing_time / (self.completed_count + self.failed_count) if (self.completed_count + self.failed_count) > 0 else 0
        }
    
    def get_summary_message(self) -> str:
        """获取总结消息"""
        stats = self.get_statistics()
        
        summary = f"📊 批量处理完成统计:\n"
        summary += f"   📋 总任务数: {stats['total_tasks']}\n"
        summary += f"   ✅ 成功任务: {stats['completed_tasks']}\n"
        summary += f"   ❌ 失败任务: {stats['failed_tasks']}\n"
        summary += f"   🔄 重试次数: {self.retry_count}\n"
        summary += f"   📈 成功率: {stats['success_rate']:.1f}%\n"
        summary += f"   ⏱️ 总处理时间: {stats['total_processing_time']:.1f}秒\n"
        summary += f"   ⏱️ 平均处理时间: {stats['average_processing_time']:.1f}秒"
        
        if stats['failed_tasks'] > 0:
            summary += f"\n\n❌ 失败任务列表:"
            for task in self.failed_tasks:
                summary += f"\n   • {task.task_name}: {task.error_message}"
        
        return summary
    
    def is_all_completed(self) -> bool:
        """检查是否所有任务都已完成"""
        return len(self.completed_tasks) + len(self.failed_tasks) == self.total_tasks
    
    def has_retry_tasks(self) -> bool:
        """检查是否有重试任务"""
        return len(self.get_retry_tasks()) > 0
    
    def clear_completed_tasks(self) -> None:
        """清理已完成的任务"""
        self.completed_tasks.clear()
        self.failed_tasks.clear()
        self.retry_tasks.clear()
        self.completed_count = 0
        self.failed_count = 0
        self.retry_count = 0 