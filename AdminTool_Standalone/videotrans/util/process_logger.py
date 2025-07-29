#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强的日志处理和错误恢复模块
"""

import os
import time
from pathlib import Path
from videotrans.configure import config

class ProcessLogger:
    """处理过程日志记录器"""
    
    def __init__(self, process_name: str):
        self.process_name = process_name
        self.start_time = time.time()
        self.log_file = Path(config.LOGS_DIR) / f"{process_name}_{int(self.start_time)}.log"
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def log_step(self, step: str, status: str, details: str = ""):
        """记录处理步骤"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        elapsed = time.time() - self.start_time
        
        log_entry = f"[{timestamp}] [{elapsed:.2f}s] {self.process_name} - {step}: {status}"
        if details:
            log_entry += f" - {details}"
        
        # 写入专门的日志文件
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")
        
        # 也写入主日志
        config.logger.info(log_entry)
    
    def log_error(self, error: str, exception: Exception = None):
        """记录错误"""
        self.log_step("ERROR", error, str(exception) if exception else "")
    
    def log_success(self, message: str):
        """记录成功"""
        self.log_step("SUCCESS", message)

def create_process_monitor(process_name: str):
    """创建处理过程监控器"""
    return ProcessLogger(process_name)

# 文件验证工具
def verify_audio_file(file_path: str) -> dict:
    """验证音频文件"""
    result = {
        'exists': False,
        'size': 0,
        'duration': 0,
        'valid': False,
        'issues': []
    }
    
    try:
        if not os.path.exists(file_path):
            result['issues'].append('文件不存在')
            return result
        
        result['exists'] = True
        result['size'] = os.path.getsize(file_path)
        
        if result['size'] < 1000:
            result['issues'].append(f'文件过小: {result["size"]} 字节')
        
        # 尝试获取音频时长
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_file(file_path)
            result['duration'] = len(audio)
            
            if result['duration'] < 100:
                result['issues'].append(f'时长过短: {result["duration"]}ms')
            
        except Exception as e:
            result['issues'].append(f'音频格式错误: {e}')
        
        result['valid'] = len(result['issues']) == 0
        
    except Exception as e:
        result['issues'].append(f'验证失败: {e}')
    
    return result
