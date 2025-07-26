#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
性能优化工具 - 解决Mac端处理缓慢问题
主要优化：
1. 批量FFmpeg操作减少调用次数
2. Mac系统特定优化（videotoolbox硬件加速）
3. 内存优化和并行处理
4. 智能缓存机制
"""

import os
import platform
import subprocess
import multiprocessing
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import tempfile
import shutil

from videotrans.configure import config


class PerformanceOptimizer:
    """性能优化器"""
    
    def __init__(self):
        self.system = platform.system()
        self.is_mac = self.system == "Darwin"
        self.is_windows = self.system == "Windows" 
        self.cpu_count = multiprocessing.cpu_count()
        
        # Mac优化参数
        self.max_threads = min(4, self.cpu_count) if self.is_mac else min(6, self.cpu_count)
        self.temp_dir = Path(config.TEMP_DIR) / "performance_cache"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        config.logger.info(f"🚀 性能优化器初始化 - 系统: {self.system}, 线程: {self.max_threads}")

    def optimize_ffmpeg_batch(self, operations: List[Dict]) -> List[str]:
        """批量FFmpeg操作优化"""
        config.logger.info(f"⚡ 批量FFmpeg优化: {len(operations)}个操作")
        start_time = time.time()
        
        # 按类型分组操作
        grouped_ops = self._group_operations(operations)
        
        # 并行执行每组操作
        results = []
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = []
            
            for op_type, ops in grouped_ops.items():
                if op_type == 'audio_extract':
                    future = executor.submit(self._batch_audio_extract, ops)
                elif op_type == 'video_segment':
                    future = executor.submit(self._batch_video_segment, ops)
                elif op_type == 'audio_convert':
                    future = executor.submit(self._batch_audio_convert, ops)
                else:
                    # 单独处理
                    for op in ops:
                        future = executor.submit(self._single_ffmpeg_operation, op)
                        futures.append(future)
                    continue
                
                futures.append(future)
            
            # 收集结果
            for future in as_completed(futures):
                try:
                    result = future.result(timeout=300)  # 5分钟超时
                    if isinstance(result, list):
                        results.extend(result)
                    else:
                        results.append(result)
                except Exception as e:
                    config.logger.error(f"❌ 批量操作失败: {str(e)}")
        
        elapsed = time.time() - start_time
        config.logger.info(f"✅ 批量FFmpeg完成: {elapsed:.1f}秒")
        return results

    def _group_operations(self, operations: List[Dict]) -> Dict[str, List[Dict]]:
        """按类型分组操作"""
        groups = {}
        for op in operations:
            op_type = op.get('type', 'unknown')
            if op_type not in groups:
                groups[op_type] = []
            groups[op_type].append(op)
        return groups

    def _batch_audio_extract(self, operations: List[Dict]) -> List[str]:
        """批量音频提取优化"""
        config.logger.debug(f"🎵 批量音频提取: {len(operations)}个")
        
        if len(operations) == 1:
            return [self._single_audio_extract(operations[0])]
        
        # 创建临时脚本文件
        script_file = self.temp_dir / f"batch_audio_{int(time.time())}.txt"
        output_files = []
        
        with open(script_file, 'w') as f:
            for i, op in enumerate(operations):
                input_file = op['input']
                start_time = op.get('start_time', 0)
                duration = op.get('duration', None)
                output_file = self.temp_dir / f"audio_batch_{i}_{int(time.time())}.mp3"
                output_files.append(str(output_file))
                
                # FFmpeg命令
                cmd_parts = [
                    'ffmpeg', '-y', '-ss', str(start_time)
                ]
                if duration:
                    cmd_parts.extend(['-t', str(duration)])
                cmd_parts.extend([
                    '-i', input_file,
                    '-vn', '-acodec', 'mp3', '-ab', '128k'
                ])
                
                # Mac优化
                if self.is_mac:
                    cmd_parts.extend(['-threads', '2'])  # Mac限制线程数避免过热
                
                cmd_parts.append(str(output_file))
                f.write(' '.join(cmd_parts) + '\n')
        
        # 并行执行
        try:
            with ThreadPoolExecutor(max_workers=min(2, len(operations))) as executor:
                futures = []
                with open(script_file, 'r') as f:
                    for line in f:
                        if line.strip():
                            future = executor.submit(self._run_command, line.strip().split())
                            futures.append(future)
                
                for future in as_completed(futures):
                    future.result()  # 等待完成
            
            return output_files
            
        except Exception as e:
            config.logger.error(f"❌ 批量音频提取失败: {str(e)}")
            return []
        finally:
            if script_file.exists():
                script_file.unlink()

    def _batch_video_segment(self, operations: List[Dict]) -> List[str]:
        """批量视频片段处理优化"""
        config.logger.debug(f"🎬 批量视频处理: {len(operations)}个")
        
        output_files = []
        
        # Mac使用videotoolbox硬件加速
        base_cmd = ['ffmpeg', '-y']
        if self.is_mac:
            base_cmd.extend(['-hwaccel', 'videotoolbox'])
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = []
            
            for i, op in enumerate(operations):
                output_file = self.temp_dir / f"video_segment_{i}_{int(time.time())}.mp4"
                output_files.append(str(output_file))
                
                cmd = base_cmd.copy()
                cmd.extend([
                    '-ss', str(op.get('start_time', 0)),
                    '-t', str(op.get('duration', 10)),
                    '-i', op['input']
                ])
                
                # 速度调整
                speed = op.get('speed', 1.0)
                if speed != 1.0:
                    cmd.extend(['-filter:v', f'setpts={1/speed}*PTS'])
                
                # 编码优化
                if self.is_mac:
                    cmd.extend(['-c:v', 'h264_videotoolbox', '-b:v', '2M'])
                else:
                    cmd.extend(['-c:v', 'libx264', '-preset', 'fast', '-crf', '23'])
                
                cmd.append(str(output_file))
                
                future = executor.submit(self._run_command, cmd)
                futures.append(future)
            
            # 等待所有任务完成
            for future in as_completed(futures):
                try:
                    future.result(timeout=180)  # 3分钟超时
                except Exception as e:
                    config.logger.warning(f"⚠️ 视频片段处理失败: {str(e)}")
        
        return output_files

    def _batch_audio_convert(self, operations: List[Dict]) -> List[str]:
        """批量音频转换优化"""
        config.logger.debug(f"🔄 批量音频转换: {len(operations)}个")
        
        # 使用FFmpeg的concat功能一次性处理多个文件
        if len(operations) > 5:
            return self._ffmpeg_concat_convert(operations)
        else:
            return self._parallel_audio_convert(operations)

    def _ffmpeg_concat_convert(self, operations: List[Dict]) -> List[str]:
        """FFmpeg concat优化转换"""
        concat_file = self.temp_dir / f"concat_list_{int(time.time())}.txt"
        output_files = []
        
        try:
            with open(concat_file, 'w') as f:
                for op in operations:
                    f.write(f"file '{op['input']}'\n")
            
            output_file = self.temp_dir / f"batch_converted_{int(time.time())}.mp3"
            
            cmd = [
                'ffmpeg', '-y', '-f', 'concat', '-safe', '0',
                '-i', str(concat_file),
                '-c:a', 'mp3', '-ab', '128k'
            ]
            
            if self.is_mac:
                cmd.extend(['-threads', '2'])
            
            cmd.append(str(output_file))
            
            self._run_command(cmd)
            output_files.append(str(output_file))
            
            return output_files
            
        except Exception as e:
            config.logger.error(f"❌ concat转换失败: {str(e)}")
            return []
        finally:
            if concat_file.exists():
                concat_file.unlink()

    def _parallel_audio_convert(self, operations: List[Dict]) -> List[str]:
        """并行音频转换"""
        output_files = []
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = []
            
            for i, op in enumerate(operations):
                output_file = self.temp_dir / f"converted_{i}_{int(time.time())}.mp3"
                output_files.append(str(output_file))
                
                cmd = [
                    'ffmpeg', '-y', '-i', op['input'],
                    '-c:a', 'mp3', '-ab', '128k'
                ]
                
                if self.is_mac:
                    cmd.extend(['-threads', '1'])  # Mac单线程避免争夺
                
                cmd.append(str(output_file))
                
                future = executor.submit(self._run_command, cmd)
                futures.append(future)
            
            for future in as_completed(futures):
                try:
                    future.result(timeout=120)
                except Exception as e:
                    config.logger.warning(f"⚠️ 音频转换失败: {str(e)}")
        
        return output_files

    def _single_ffmpeg_operation(self, operation: Dict) -> str:
        """单个FFmpeg操作"""
        cmd = operation.get('command', [])
        if not cmd:
            return ""
        
        try:
            self._run_command(cmd)
            return operation.get('output', '')
        except Exception as e:
            config.logger.error(f"❌ 单个操作失败: {str(e)}")
            return ""

    def _single_audio_extract(self, operation: Dict) -> str:
        """单个音频提取"""
        try:
            input_file = operation['input']
            start_time = operation.get('start_time', 0)
            duration = operation.get('duration', None)
            output_file = self.temp_dir / f"single_audio_{int(time.time())}.mp3"
            
            cmd = ['ffmpeg', '-y', '-ss', str(start_time)]
            if duration:
                cmd.extend(['-t', str(duration)])
            cmd.extend([
                '-i', input_file,
                '-vn', '-acodec', 'mp3', '-ab', '128k'
            ])
            
            if self.is_mac:
                cmd.extend(['-threads', '2'])
            
            cmd.append(str(output_file))
            
            self._run_command(cmd)
            return str(output_file)
            
        except Exception as e:
            config.logger.error(f"❌ 单个音频提取失败: {str(e)}")
            return ""

    def _run_command(self, cmd: List[str]) -> subprocess.CompletedProcess:
        """优化的命令执行"""
        try:
            kwargs = {
                'capture_output': True,
                'text': True,
                'timeout': 300,  # 5分钟超时
                'check': True
            }
            
            # Windows优化
            if self.is_windows:
                kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
            
            # Mac优化 - 设置较低优先级避免系统卡顿
            if self.is_mac:
                cmd = ['nice', '-n', '5'] + cmd
            
            return subprocess.run(cmd, **kwargs)
            
        except subprocess.TimeoutExpired:
            config.logger.error(f"❌ 命令执行超时: {' '.join(cmd[:3])}...")
            raise
        except subprocess.CalledProcessError as e:
            config.logger.error(f"❌ 命令执行失败: {e.stderr}")
            raise

    def optimize_memory_usage(self) -> Dict[str, Any]:
        """内存使用优化"""
        import gc
        import psutil
        
        # 强制垃圾回收
        gc.collect()
        
        # 获取内存使用情况
        process = psutil.Process()
        memory_info = process.memory_info()
        
        # Mac系统内存优化
        if self.is_mac:
            # 清理系统缓存（如果权限允许）
            try:
                subprocess.run(['sudo', 'purge'], check=False, timeout=30)
            except:
                pass
        
        return {
            'memory_mb': memory_info.rss / 1024 / 1024,
            'virtual_memory_mb': memory_info.vms / 1024 / 1024,
            'cpu_percent': process.cpu_percent(),
            'optimized': True
        }

    def get_optimal_settings(self) -> Dict[str, Any]:
        """获取系统优化设置"""
        settings = {
            'max_threads': self.max_threads,
            'batch_size': 5 if self.is_mac else 8,
            'memory_limit_mb': 2048 if self.is_mac else 4096,
            'ffmpeg_preset': 'fast' if self.is_mac else 'medium',
            'enable_hardware_accel': self.is_mac,
            'temp_cleanup_interval': 300  # 5分钟
        }
        
        # Mac特定优化
        if self.is_mac:
            settings.update({
                'use_videotoolbox': True,
                'thread_priority': 'low',
                'memory_pressure_aware': True
            })
        
        return settings

    def cleanup_temp_files(self):
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                # 只清理超过1小时的临时文件
                cutoff_time = time.time() - 3600
                
                for file_path in self.temp_dir.iterdir():
                    if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                        file_path.unlink()
                        
        except Exception as e:
            config.logger.warning(f"⚠️ 临时文件清理失败: {str(e)}")

    def get_performance_report(self) -> Dict[str, Any]:
        """获取性能报告"""
        import psutil
        
        cpu_count = psutil.cpu_count()
        memory = psutil.virtual_memory()
        
        return {
            'system': self.system,
            'cpu_cores': cpu_count,
            'memory_total_gb': memory.total / 1024**3,
            'memory_available_gb': memory.available / 1024**3,
            'memory_percent': memory.percent,
            'recommended_threads': self.max_threads,
            'optimizations_active': [
                'batch_ffmpeg' if not self.is_mac else 'batch_ffmpeg_conservative',
                'hardware_accel' if self.is_mac else 'software_optimized',
                'memory_aware',
                'temp_cleanup'
            ]
        } 