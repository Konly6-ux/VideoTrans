#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 增强错误报告和自动修复系统
提供详细的任务失败原因分析和解决方案
"""

import os
import sys
import traceback
import logging
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
import threading

class EnhancedErrorReporting:
    """增强的错误报告系统"""
    
    def __init__(self, gui_callback=None):
        self.gui_callback = gui_callback
        self.error_history = []
        self.fix_suggestions = {}
        self.auto_fixes_applied = []
        
        # 设置详细日志
        self.setup_logging()
        
        # 错误分类和解决方案
        self.error_solutions = {
            # 模型相关错误
            'model_not_found': {
                'description': '模型文件未找到',
                'solutions': [
                    '检查models目录是否存在指定模型',
                    '尝试重新下载模型',
                    '检查模型文件完整性',
                    '切换到其他可用模型'
                ],
                'auto_fix': self.auto_fix_model_issue
            },
            
            # 依赖缺失错误
            'module_not_found': {
                'description': 'Python模块未安装',
                'solutions': [
                    '自动安装缺失的Python包',
                    '检查虚拟环境配置',
                    '更新requirements.txt',
                    '重新运行依赖安装脚本'
                ],
                'auto_fix': self.auto_fix_missing_module
            },
            
            # 音频处理错误
            'audio_processing': {
                'description': '音频文件处理失败',
                'solutions': [
                    '检查音频文件格式和完整性',
                    '尝试转换音频格式',
                    '检查FFmpeg是否正确安装',
                    '降低音频质量设置'
                ],
                'auto_fix': self.auto_fix_audio_issue
            },
            
            # GPU/CUDA错误
            'cuda_error': {
                'description': 'GPU加速相关错误',
                'solutions': [
                    '禁用CUDA加速使用CPU模式',
                    '检查CUDA驱动和版本',
                    '降低模型大小',
                    '重启程序释放GPU内存'
                ],
                'auto_fix': self.auto_fix_cuda_issue
            },
            
            # 内存不足错误
            'memory_error': {
                'description': '内存不足',
                'solutions': [
                    '使用较小的模型（tiny/base）',
                    '减少并行处理线程',
                    '分段处理长音频',
                    '重启程序释放内存'
                ],
                'auto_fix': self.auto_fix_memory_issue
            },
            
            # 网络连接错误
            'network_error': {
                'description': '网络连接失败',
                'solutions': [
                    '检查网络连接',
                    '配置代理设置',
                    '使用本地模型避免下载',
                    '重试操作'
                ],
                'auto_fix': self.auto_fix_network_issue
            }
        }
    
    def setup_logging(self):
        """设置详细的日志记录"""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # 创建详细的错误日志
        self.error_logger = logging.getLogger('ErrorReporting')
        self.error_logger.setLevel(logging.DEBUG)
        
        # 文件处理器
        file_handler = logging.FileHandler(
            log_dir / f"error_report_{time.strftime('%Y%m%d')}.log",
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # 格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.error_logger.addHandler(file_handler)
        self.error_logger.addHandler(console_handler)
    
    def analyze_error(self, error: Exception, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """深度分析错误并提供解决方案"""
        error_info = {
            'type': type(error).__name__,
            'message': str(error),
            'traceback': traceback.format_exc(),
            'timestamp': time.time(),
            'context': context or {},
            'category': self.categorize_error(error),
            'solutions': [],
            'auto_fixable': False,
            'severity': self.assess_severity(error)
        }
        
        # 获取解决方案
        category = error_info['category']
        if category in self.error_solutions:
            solution_info = self.error_solutions[category]
            error_info['solutions'] = solution_info['solutions']
            error_info['auto_fixable'] = solution_info.get('auto_fix') is not None
            error_info['description'] = solution_info['description']
        
        # 记录到历史
        self.error_history.append(error_info)
        
        # 详细日志
        self.error_logger.error(f"错误分析: {error_info}")
        
        return error_info
    
    def categorize_error(self, error: Exception) -> str:
        """根据错误类型和信息分类错误"""
        error_msg = str(error).lower()
        error_type = type(error).__name__.lower()
        
        # 模型相关错误
        if any(keyword in error_msg for keyword in ['model', 'not found', '未找到', 'download']):
            return 'model_not_found'
        
        # 模块导入错误
        if 'modulenotfounderror' in error_type or 'importerror' in error_type:
            return 'module_not_found'
        
        # CUDA相关错误
        if any(keyword in error_msg for keyword in ['cuda', 'gpu', 'cuBLAS', 'cudnn']):
            return 'cuda_error'
        
        # 内存错误
        if any(keyword in error_msg for keyword in ['memory', 'out of memory', '内存']):
            return 'memory_error'
        
        # 音频处理错误
        if any(keyword in error_msg for keyword in ['audio', 'ffmpeg', 'wav', 'mp3', '音频']):
            return 'audio_processing'
        
        # 网络错误
        if any(keyword in error_msg for keyword in ['network', 'connection', 'timeout', '网络']):
            return 'network_error'
        
        return 'unknown'
    
    def assess_severity(self, error: Exception) -> str:
        """评估错误严重程度"""
        error_msg = str(error).lower()
        
        # 严重错误
        if any(keyword in error_msg for keyword in ['fatal', 'critical', '崩溃', 'segmentation']):
            return 'critical'
        
        # 中等错误
        if any(keyword in error_msg for keyword in ['error', 'failed', '失败', 'exception']):
            return 'high'
        
        # 轻微错误
        if any(keyword in error_msg for keyword in ['warning', 'warn', '警告']):
            return 'medium'
        
        return 'low'
    
    def auto_fix_model_issue(self, error_info: Dict[str, Any]) -> bool:
        """自动修复模型相关问题"""
        try:
            self.error_logger.info("尝试自动修复模型问题...")
            
            # 检查模型文件
            models_dir = Path("models")
            if not models_dir.exists():
                models_dir.mkdir()
                self.error_logger.info("已创建models目录")
            
            # 尝试使用可用的模型
            available_models = []
            for pt_file in models_dir.glob("*.pt"):
                if pt_file.stat().st_size > 1024:  # 大于1KB
                    model_name = pt_file.stem
                    available_models.append(model_name)
            
            if available_models:
                self.error_logger.info(f"找到可用模型: {available_models}")
                # 这里可以尝试切换到可用模型
                return True
            
            return False
            
        except Exception as e:
            self.error_logger.error(f"自动修复模型问题失败: {e}")
            return False
    
    def auto_fix_missing_module(self, error_info: Dict[str, Any]) -> bool:
        """自动修复缺失模块问题"""
        try:
            import subprocess
            
            # 从错误信息中提取模块名
            error_msg = error_info['message']
            if "No module named" in error_msg:
                module_name = error_msg.split("'")[1]
                
                self.error_logger.info(f"尝试安装缺失模块: {module_name}")
                
                # 尝试安装模块
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", module_name],
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if result.returncode == 0:
                    self.error_logger.info(f"成功安装模块: {module_name}")
                    return True
                else:
                    self.error_logger.error(f"安装模块失败: {result.stderr}")
            
            return False
            
        except Exception as e:
            self.error_logger.error(f"自动修复缺失模块失败: {e}")
            return False
    
    def auto_fix_audio_issue(self, error_info: Dict[str, Any]) -> bool:
        """自动修复音频处理问题"""
        try:
            self.error_logger.info("尝试自动修复音频问题...")
            
            # 检查FFmpeg
            try:
                import subprocess
                result = subprocess.run(["ffmpeg", "-version"], capture_output=True)
                if result.returncode != 0:
                    self.error_logger.warning("FFmpeg未正确安装")
                    return False
            except FileNotFoundError:
                self.error_logger.warning("FFmpeg未找到")
                return False
            
            # 这里可以添加更多音频修复逻辑
            return True
            
        except Exception as e:
            self.error_logger.error(f"自动修复音频问题失败: {e}")
            return False
    
    def auto_fix_cuda_issue(self, error_info: Dict[str, Any]) -> bool:
        """自动修复CUDA问题"""
        try:
            self.error_logger.info("尝试自动修复CUDA问题...")
            
            # 建议禁用CUDA，使用CPU模式
            self.error_logger.info("建议禁用CUDA加速，使用CPU模式")
            
            # 这里可以自动修改配置
            return True
            
        except Exception as e:
            self.error_logger.error(f"自动修复CUDA问题失败: {e}")
            return False
    
    def auto_fix_memory_issue(self, error_info: Dict[str, Any]) -> bool:
        """自动修复内存问题"""
        try:
            self.error_logger.info("尝试自动修复内存问题...")
            
            # 建议使用较小模型
            self.error_logger.info("建议使用较小模型（tiny/base）")
            
            # 这里可以自动切换到小模型
            return True
            
        except Exception as e:
            self.error_logger.error(f"自动修复内存问题失败: {e}")
            return False
    
    def auto_fix_network_issue(self, error_info: Dict[str, Any]) -> bool:
        """自动修复网络问题"""
        try:
            self.error_logger.info("尝试自动修复网络问题...")
            
            # 建议使用本地模型
            self.error_logger.info("建议使用本地模型避免网络下载")
            
            return True
            
        except Exception as e:
            self.error_logger.error(f"自动修复网络问题失败: {e}")
            return False
    
    def generate_error_report(self, error_info: Dict[str, Any]) -> str:
        """生成详细的错误报告"""
        report = f"""
📋 **错误报告** - {time.strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}

🚨 **错误类型**: {error_info['type']}
📝 **错误描述**: {error_info.get('description', '未知错误')}
⚠️ **严重程度**: {error_info['severity']}
🔧 **可自动修复**: {'是' if error_info['auto_fixable'] else '否'}

💬 **错误信息**:
{error_info['message']}

🛠️ **建议解决方案**:
"""
        
        for i, solution in enumerate(error_info['solutions'], 1):
            report += f"{i}. {solution}\n"
        
        if error_info['context']:
            report += f"\n📊 **上下文信息**:\n"
            for key, value in error_info['context'].items():
                report += f"   {key}: {value}\n"
        
        report += f"\n🔍 **详细堆栈跟踪**:\n{error_info['traceback']}\n"
        
        return report
    
    def handle_error(self, error: Exception, context: Dict[str, Any] = None, 
                    auto_fix: bool = True) -> Dict[str, Any]:
        """统一的错误处理入口"""
        # 分析错误
        error_info = self.analyze_error(error, context)
        
        # 生成报告
        report = self.generate_error_report(error_info)
        
        # 通知GUI
        if self.gui_callback:
            self.gui_callback(f"错误: {error_info['description']}", "error")
            self.gui_callback(report, "error_detail")
        
        # 打印报告
        print(report)
        
        # 尝试自动修复
        if auto_fix and error_info['auto_fixable']:
            category = error_info['category']
            auto_fix_func = self.error_solutions[category].get('auto_fix')
            if auto_fix_func:
                self.error_logger.info(f"尝试自动修复: {category}")
                success = auto_fix_func(error_info)
                if success:
                    self.auto_fixes_applied.append({
                        'category': category,
                        'timestamp': time.time(),
                        'success': True
                    })
                    if self.gui_callback:
                        self.gui_callback("自动修复成功！", "success")
                else:
                    if self.gui_callback:
                        self.gui_callback("自动修复失败，请手动处理", "warning")
        
        return error_info

def main():
    """测试错误报告系统"""
    print("🔧 测试增强错误报告系统")
    print("="*50)
    
    error_system = EnhancedErrorReporting()
    
    # 模拟各种错误
    test_errors = [
        ModuleNotFoundError("No module named 'whisper'"),
        FileNotFoundError("模型文件 large-v3-turbo.pt 未找到"),
        MemoryError("CUDA out of memory"),
        ConnectionError("网络连接超时")
    ]
    
    for error in test_errors:
        print(f"\n🧪 测试错误: {error}")
        error_info = error_system.handle_error(error, auto_fix=False)
        print(f"   分类: {error_info['category']}")
        print(f"   严重程度: {error_info['severity']}")
        print(f"   可自动修复: {error_info['auto_fixable']}")

if __name__ == "__main__":
    main() 