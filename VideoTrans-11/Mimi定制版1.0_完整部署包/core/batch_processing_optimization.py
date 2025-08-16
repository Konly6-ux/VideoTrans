#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 - 批量处理优化系统
提供多线程并行处理、智能队列管理、任务调度和性能优化
"""

import sys
import os
import time
import threading
import queue
import json
import psutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, Future
import subprocess

try:
    from PySide6.QtCore import QThread, Signal, QTimer, QMutex, QMutexLocker
    from PySide6.QtWidgets import QApplication
    HAS_QT = True
except ImportError:
    HAS_QT = False
    # 模拟Qt类以便在没有Qt的环境中运行
    class QThread:
        def __init__(self):
            self._running = False
        def start(self):
            self._running = True
        def quit(self):
            self._running = False
        def wait(self):
            pass
    
    class Signal:
        def __init__(self, *args):
            self.callbacks = []
        def connect(self, callback):
            self.callbacks.append(callback)
        def emit(self, *args):
            for callback in self.callbacks:
                callback(*args)

class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"      # 等待中
    RUNNING = "running"      # 运行中
    PAUSED = "paused"        # 暂停中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"        # 失败
    CANCELLED = "cancelled"  # 已取消

class TaskPriority(Enum):
    """任务优先级"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4

@dataclass
class TaskInfo:
    """任务信息"""
    id: str
    name: str
    video_path: str
    output_path: str
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.NORMAL
    progress: float = 0.0
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    error_message: Optional[str] = None
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def duration(self) -> Optional[float]:
        """任务执行时长"""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        elif self.start_time:
            return time.time() - self.start_time
        return None
    
    @property
    def is_completed(self) -> bool:
        """是否已完成"""
        return self.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]

@dataclass
class BatchStatistics:
    """批量处理统计信息"""
    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    cancelled_tasks: int = 0
    running_tasks: int = 0
    pending_tasks: int = 0
    total_processing_time: float = 0.0
    average_task_time: float = 0.0
    success_rate: float = 0.0
    throughput: float = 0.0  # 任务/小时
    
    def update(self, tasks: List[TaskInfo]):
        """更新统计信息"""
        self.total_tasks = len(tasks)
        self.completed_tasks = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        self.failed_tasks = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        self.cancelled_tasks = sum(1 for t in tasks if t.status == TaskStatus.CANCELLED)
        self.running_tasks = sum(1 for t in tasks if t.status == TaskStatus.RUNNING)
        self.pending_tasks = sum(1 for t in tasks if t.status == TaskStatus.PENDING)
        
        completed_durations = [t.duration for t in tasks if t.duration and t.status == TaskStatus.COMPLETED]
        if completed_durations:
            self.total_processing_time = sum(completed_durations)
            self.average_task_time = self.total_processing_time / len(completed_durations)
        
        if self.total_tasks > 0:
            self.success_rate = self.completed_tasks / self.total_tasks * 100
        
        if self.total_processing_time > 0:
            self.throughput = self.completed_tasks / (self.total_processing_time / 3600)

class TaskWorker(QThread):
    """任务工作线程"""
    
    progress_updated = Signal(str, float)  # task_id, progress
    task_completed = Signal(str, bool, str)  # task_id, success, message
    status_changed = Signal(str, str)  # task_id, status
    
    def __init__(self, worker_id: str, task_processor: Callable):
        super().__init__()
        self.worker_id = worker_id
        self.task_processor = task_processor
        self.current_task = None
        self.is_paused = False
        self.should_stop = False
        self.task_queue = queue.Queue()
        
    def add_task(self, task: TaskInfo):
        """添加任务到队列"""
        self.task_queue.put(task)
    
    def pause(self):
        """暂停工作线程"""
        self.is_paused = True
        if self.current_task:
            self.current_task.status = TaskStatus.PAUSED
            self.status_changed.emit(self.current_task.id, TaskStatus.PAUSED.value)
    
    def resume(self):
        """恢复工作线程"""
        self.is_paused = False
        if self.current_task:
            self.current_task.status = TaskStatus.RUNNING
            self.status_changed.emit(self.current_task.id, TaskStatus.RUNNING.value)
    
    def stop(self):
        """停止工作线程"""
        self.should_stop = True
        if self.current_task:
            self.current_task.status = TaskStatus.CANCELLED
            self.status_changed.emit(self.current_task.id, TaskStatus.CANCELLED.value)
        self.quit()
        self.wait()
    
    def run(self):
        """工作线程主循环"""
        while not self.should_stop:
            try:
                # 等待任务
                task = self.task_queue.get(timeout=1.0)
                if task is None:  # 停止信号
                    break
                
                self.current_task = task
                
                # 检查暂停状态
                while self.is_paused and not self.should_stop:
                    time.sleep(0.1)
                
                if self.should_stop:
                    break
                
                # 处理任务
                self._process_task(task)
                
            except queue.Empty:
                continue
            except Exception as e:
                if self.current_task:
                    self.current_task.status = TaskStatus.FAILED
                    self.current_task.error_message = str(e)
                    self.task_completed.emit(self.current_task.id, False, str(e))
            finally:
                self.current_task = None
    
    def _process_task(self, task: TaskInfo):
        """处理单个任务"""
        try:
            # 更新任务状态
            task.status = TaskStatus.RUNNING
            task.start_time = time.time()
            self.status_changed.emit(task.id, TaskStatus.RUNNING.value)
            
            # 进度回调函数
            def progress_callback(progress: float):
                task.progress = progress
                self.progress_updated.emit(task.id, progress)
                
                # 检查暂停和停止状态
                while self.is_paused and not self.should_stop:
                    time.sleep(0.1)
                
                if self.should_stop:
                    raise InterruptedError("任务被中断")
            
            # 调用任务处理器
            result = self.task_processor(task, progress_callback)
            
            # 任务完成
            task.status = TaskStatus.COMPLETED
            task.end_time = time.time()
            task.progress = 100.0
            
            self.task_completed.emit(task.id, True, "任务完成")
            self.status_changed.emit(task.id, TaskStatus.COMPLETED.value)
            
        except InterruptedError:
            # 任务被中断
            task.status = TaskStatus.CANCELLED
            task.end_time = time.time()
            self.task_completed.emit(task.id, False, "任务被中断")
            self.status_changed.emit(task.id, TaskStatus.CANCELLED.value)
            
        except Exception as e:
            # 任务失败
            task.status = TaskStatus.FAILED
            task.end_time = time.time()
            task.error_message = str(e)
            self.task_completed.emit(task.id, False, str(e))
            self.status_changed.emit(task.id, TaskStatus.FAILED.value)

class IntelligentTaskQueue:
    """智能任务队列"""
    
    def __init__(self):
        self.tasks: Dict[str, TaskInfo] = {}
        self.dependency_graph: Dict[str, List[str]] = {}
        self.mutex = threading.Lock() if not HAS_QT else QMutex()
    
    def add_task(self, task: TaskInfo) -> bool:
        """添加任务"""
        with QMutexLocker(self.mutex) if HAS_QT else self.mutex:
            if task.id in self.tasks:
                return False
            
            self.tasks[task.id] = task
            self.dependency_graph[task.id] = task.dependencies.copy()
            return True
    
    def get_ready_tasks(self) -> List[TaskInfo]:
        """获取可以执行的任务（依赖已满足）"""
        with QMutexLocker(self.mutex) if HAS_QT else self.mutex:
            ready_tasks = []
            
            for task_id, task in self.tasks.items():
                if task.status != TaskStatus.PENDING:
                    continue
                
                # 检查依赖是否都完成
                dependencies_met = True
                for dep_id in self.dependency_graph[task_id]:
                    if dep_id not in self.tasks:
                        dependencies_met = False
                        break
                    if self.tasks[dep_id].status != TaskStatus.COMPLETED:
                        dependencies_met = False
                        break
                
                if dependencies_met:
                    ready_tasks.append(task)
            
            # 按优先级排序
            ready_tasks.sort(key=lambda t: t.priority.value, reverse=True)
            return ready_tasks
    
    def get_task(self, task_id: str) -> Optional[TaskInfo]:
        """获取任务"""
        with QMutexLocker(self.mutex) if HAS_QT else self.mutex:
            return self.tasks.get(task_id)
    
    def update_task_status(self, task_id: str, status: TaskStatus):
        """更新任务状态"""
        with QMutexLocker(self.mutex) if HAS_QT else self.mutex:
            if task_id in self.tasks:
                self.tasks[task_id].status = status
    
    def get_all_tasks(self) -> List[TaskInfo]:
        """获取所有任务"""
        with QMutexLocker(self.mutex) if HAS_QT else self.mutex:
            return list(self.tasks.values())
    
    def remove_task(self, task_id: str) -> bool:
        """移除任务"""
        with QMutexLocker(self.mutex) if HAS_QT else self.mutex:
            if task_id in self.tasks:
                del self.tasks[task_id]
                del self.dependency_graph[task_id]
                
                # 移除其他任务中对此任务的依赖
                for deps in self.dependency_graph.values():
                    if task_id in deps:
                        deps.remove(task_id)
                
                return True
            return False

class BatchProcessingManager:
    """批量处理管理器"""
    
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or min(8, os.cpu_count() or 4)
        self.task_queue = IntelligentTaskQueue()
        self.workers: List[TaskWorker] = []
        self.task_processor = None
        self.statistics = BatchStatistics()
        
        # 事件回调
        self.on_task_completed = None
        self.on_progress_updated = None
        self.on_status_changed = None
        self.on_batch_completed = None
        
        # 监控线程
        self.monitor_thread = None
        self.is_running = False
        
        # 性能监控
        self.start_time = None
        self.peak_memory_usage = 0
        self.peak_cpu_usage = 0
    
    def set_task_processor(self, processor: Callable[[TaskInfo, Callable], Any]):
        """设置任务处理器"""
        self.task_processor = processor
    
    def add_task(self, task: TaskInfo) -> bool:
        """添加任务"""
        return self.task_queue.add_task(task)
    
    def add_batch_tasks(self, tasks: List[TaskInfo]) -> int:
        """批量添加任务"""
        added_count = 0
        for task in tasks:
            if self.add_task(task):
                added_count += 1
        return added_count
    
    def start_processing(self) -> bool:
        """开始批量处理"""
        if self.is_running:
            return False
        
        if not self.task_processor:
            raise ValueError("未设置任务处理器")
        
        self.is_running = True
        self.start_time = time.time()
        
        # 创建工作线程
        self._create_workers()
        
        # 启动监控线程
        self._start_monitor()
        
        return True
    
    def _create_workers(self):
        """创建工作线程"""
        for i in range(self.max_workers):
            worker = TaskWorker(f"worker_{i}", self.task_processor)
            
            # 连接信号
            worker.progress_updated.connect(self._on_worker_progress)
            worker.task_completed.connect(self._on_worker_task_completed)
            worker.status_changed.connect(self._on_worker_status_changed)
            
            self.workers.append(worker)
            worker.start()
    
    def _start_monitor(self):
        """启动监控线程"""
        def monitor_loop():
            while self.is_running:
                try:
                    self._distribute_tasks()
                    self._update_statistics()
                    self._monitor_performance()
                    time.sleep(1.0)
                except Exception as e:
                    print(f"监控线程错误: {e}")
        
        self.monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def _distribute_tasks(self):
        """分发任务给工作线程"""
        ready_tasks = self.task_queue.get_ready_tasks()
        
        for worker in self.workers:
            if ready_tasks and worker.task_queue.qsize() == 0 and worker.current_task is None:
                task = ready_tasks.pop(0)
                worker.add_task(task)
    
    def _update_statistics(self):
        """更新统计信息"""
        all_tasks = self.task_queue.get_all_tasks()
        self.statistics.update(all_tasks)
        
        # 检查是否所有任务都完成
        if all_tasks and all(task.is_completed for task in all_tasks):
            if self.is_running:
                self._finish_processing()
    
    def _monitor_performance(self):
        """监控系统性能"""
        try:
            # 监控内存使用
            memory_percent = psutil.virtual_memory().percent
            if memory_percent > self.peak_memory_usage:
                self.peak_memory_usage = memory_percent
            
            # 监控CPU使用
            cpu_percent = psutil.cpu_percent()
            if cpu_percent > self.peak_cpu_usage:
                self.peak_cpu_usage = cpu_percent
            
            # 如果资源使用过高，可以动态调整线程数
            if memory_percent > 90:
                self._reduce_workers()
            elif memory_percent < 50 and len(self.workers) < self.max_workers:
                self._increase_workers()
                
        except Exception as e:
            print(f"性能监控错误: {e}")
    
    def _reduce_workers(self):
        """减少工作线程"""
        if len(self.workers) > 1:
            worker = self.workers.pop()
            worker.stop()
            print(f"由于资源限制，减少工作线程到 {len(self.workers)} 个")
    
    def _increase_workers(self):
        """增加工作线程"""
        if len(self.workers) < self.max_workers:
            worker_id = f"worker_{len(self.workers)}"
            worker = TaskWorker(worker_id, self.task_processor)
            
            worker.progress_updated.connect(self._on_worker_progress)
            worker.task_completed.connect(self._on_worker_task_completed)
            worker.status_changed.connect(self._on_worker_status_changed)
            
            self.workers.append(worker)
            worker.start()
            print(f"增加工作线程到 {len(self.workers)} 个")
    
    def _on_worker_progress(self, task_id: str, progress: float):
        """工作线程进度更新"""
        if self.on_progress_updated:
            self.on_progress_updated(task_id, progress)
    
    def _on_worker_task_completed(self, task_id: str, success: bool, message: str):
        """工作线程任务完成"""
        if self.on_task_completed:
            self.on_task_completed(task_id, success, message)
    
    def _on_worker_status_changed(self, task_id: str, status: str):
        """工作线程状态变化"""
        if self.on_status_changed:
            self.on_status_changed(task_id, status)
    
    def pause_processing(self):
        """暂停处理"""
        for worker in self.workers:
            worker.pause()
    
    def resume_processing(self):
        """恢复处理"""
        for worker in self.workers:
            worker.resume()
    
    def stop_processing(self):
        """停止处理"""
        if not self.is_running:
            return
        
        self.is_running = False
        
        # 停止所有工作线程
        for worker in self.workers:
            worker.stop()
        
        self.workers.clear()
        
        if self.on_batch_completed:
            self.on_batch_completed(False, "批量处理被停止")
    
    def _finish_processing(self):
        """完成处理"""
        self.is_running = False
        
        # 停止所有工作线程
        for worker in self.workers:
            worker.stop()
        
        self.workers.clear()
        
        # 最终统计
        processing_time = time.time() - self.start_time if self.start_time else 0
        
        if self.on_batch_completed:
            self.on_batch_completed(True, f"批量处理完成，耗时 {processing_time:.1f} 秒")
    
    def get_status_report(self) -> Dict[str, Any]:
        """获取状态报告"""
        all_tasks = self.task_queue.get_all_tasks()
        self.statistics.update(all_tasks)
        
        return {
            "is_running": self.is_running,
            "worker_count": len(self.workers),
            "statistics": {
                "total_tasks": self.statistics.total_tasks,
                "completed_tasks": self.statistics.completed_tasks,
                "failed_tasks": self.statistics.failed_tasks,
                "running_tasks": self.statistics.running_tasks,
                "pending_tasks": self.statistics.pending_tasks,
                "success_rate": self.statistics.success_rate,
                "average_task_time": self.statistics.average_task_time,
                "throughput": self.statistics.throughput
            },
            "performance": {
                "peak_memory_usage": self.peak_memory_usage,
                "peak_cpu_usage": self.peak_cpu_usage,
                "current_memory": psutil.virtual_memory().percent,
                "current_cpu": psutil.cpu_percent()
            },
            "processing_time": time.time() - self.start_time if self.start_time else 0
        }

class BatchTaskBuilder:
    """批量任务构建器"""
    
    @staticmethod
    def create_video_processing_tasks(
        input_directory: str,
        output_directory: str,
        file_extensions: List[str] = None
    ) -> List[TaskInfo]:
        """创建视频处理任务"""
        if file_extensions is None:
            file_extensions = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv']
        
        input_path = Path(input_directory)
        output_path = Path(output_directory)
        output_path.mkdir(parents=True, exist_ok=True)
        
        tasks = []
        
        for video_file in input_path.rglob('*'):
            if video_file.is_file() and video_file.suffix.lower() in file_extensions:
                # 创建对应的输出路径
                relative_path = video_file.relative_to(input_path)
                output_file = output_path / relative_path.with_suffix('.mp4')
                output_file.parent.mkdir(parents=True, exist_ok=True)
                
                task = TaskInfo(
                    id=f"task_{len(tasks):04d}",
                    name=f"处理视频: {video_file.name}",
                    video_path=str(video_file),
                    output_path=str(output_file),
                    metadata={
                        "file_size": video_file.stat().st_size,
                        "input_format": video_file.suffix[1:],
                        "output_format": "mp4"
                    }
                )
                
                tasks.append(task)
        
        return tasks
    
    @staticmethod
    def create_dependent_tasks(tasks: List[TaskInfo], dependency_rules: Dict[str, List[str]]) -> List[TaskInfo]:
        """创建带依赖关系的任务"""
        task_map = {task.id: task for task in tasks}
        
        for task_id, deps in dependency_rules.items():
            if task_id in task_map:
                # 验证依赖任务存在
                valid_deps = [dep for dep in deps if dep in task_map]
                task_map[task_id].dependencies = valid_deps
        
        return list(task_map.values())

def example_task_processor(task: TaskInfo, progress_callback: Callable[[float], None]) -> Any:
    """示例任务处理器"""
    print(f"开始处理任务: {task.name}")
    
    # 模拟视频处理过程
    steps = ["加载视频", "音频分离", "语音识别", "翻译处理", "语音合成", "视频合成"]
    
    for i, step in enumerate(steps):
        # 模拟处理时间
        time.sleep(0.5)
        
        # 更新进度
        progress = (i + 1) / len(steps) * 100
        progress_callback(progress)
        
        print(f"  {step}... ({progress:.1f}%)")
    
    print(f"任务完成: {task.name}")
    return True

if __name__ == "__main__":
    print("[CONFIG] Mimi定制版1.0 - 批量处理优化系统测试")
    print("=" * 60)
    
    # 创建批量处理管理器
    manager = BatchProcessingManager(max_workers=3)
    manager.set_task_processor(example_task_processor)
    
    # 事件回调
    def on_task_completed(task_id: str, success: bool, message: str):
        status = "[OK] 成功" if success else "[ERROR] 失败"
        print(f"{status} 任务 {task_id}: {message}")
    
    def on_progress_updated(task_id: str, progress: float):
        print(f"[STATS] 任务 {task_id} 进度: {progress:.1f}%")
    
    def on_batch_completed(success: bool, message: str):
        print(f"\n[SUCCESS] 批量处理完成: {message}")
        
        # 显示最终统计
        report = manager.get_status_report()
        stats = report["statistics"]
        perf = report["performance"]
        
        print(f"\n[CHART] 最终统计:")
        print(f"   总任务数: {stats['total_tasks']}")
        print(f"   成功: {stats['completed_tasks']}")
        print(f"   失败: {stats['failed_tasks']}")
        print(f"   成功率: {stats['success_rate']:.1f}%")
        print(f"   平均耗时: {stats['average_task_time']:.1f}秒")
        print(f"   吞吐量: {stats['throughput']:.1f} 任务/小时")
        
        print(f"\n[DESKTOP] 性能监控:")
        print(f"   峰值内存: {perf['peak_memory_usage']:.1f}%")
        print(f"   峰值CPU: {perf['peak_cpu_usage']:.1f}%")
        print(f"   总耗时: {report['processing_time']:.1f}秒")
    
    manager.on_task_completed = on_task_completed
    manager.on_progress_updated = on_progress_updated
    manager.on_batch_completed = on_batch_completed
    
    # 创建测试任务
    tasks = []
    for i in range(5):
        task = TaskInfo(
            id=f"task_{i:03d}",
            name=f"测试视频 {i+1}",
            video_path=f"/fake/video_{i}.mp4",
            output_path=f"/fake/output_{i}.mp4",
            priority=TaskPriority.NORMAL if i % 2 == 0 else TaskPriority.HIGH
        )
        tasks.append(task)
    
    # 添加依赖关系示例
    if len(tasks) >= 3:
        tasks[2].dependencies = [tasks[0].id, tasks[1].id]
    
    # 批量添加任务
    added_count = manager.add_batch_tasks(tasks)
    print(f"[NOTE] 已添加 {added_count} 个任务")
    
    # 开始处理
    print("[START] 开始批量处理...")
    success = manager.start_processing()
    
    if success:
        # 模拟监控
        try:
            while manager.is_running:
                time.sleep(2)
                
                # 显示当前状态
                report = manager.get_status_report()
                stats = report["statistics"]
                print(f"[STATS] 当前状态: 完成 {stats['completed_tasks']}/{stats['total_tasks']}, "
                      f"运行中 {stats['running_tasks']}, 等待中 {stats['pending_tasks']}")
                
        except KeyboardInterrupt:
            print("\n⏹️ 用户中断，停止处理...")
            manager.stop_processing()
    else:
        print("[ERROR] 启动批量处理失败")
    
    print("\n[OK] 测试完成！") 