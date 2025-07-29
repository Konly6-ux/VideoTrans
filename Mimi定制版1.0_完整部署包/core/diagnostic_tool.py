#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 完整诊断分析工具
分析程序完成度、任务失败原因和优化建议
"""

import sys
import os
import importlib
import platform
import time
import json
import subprocess
import traceback
from pathlib import Path
from typing import Dict, List, Tuple, Any
import logging

class MimiDiagnostic:
    def __init__(self):
        self.start_time = time.time()
        self.results = {
            'environment': {},
            'dependencies': {},
            'modules': {},
            'functionality': {},
            'performance': {},
            'deployment': {},
            'errors': [],
            'warnings': [],
            'suggestions': []
        }
        
        # 设置日志
        logging.basicConfig(
            level=logging.INFO,
            format='[%(asctime)s] %(levelname)s: %(message)s',
            datefmt='%H:%M:%S'
        )
        self.logger = logging.getLogger(__name__)
        
    def print_header(self):
        """打印诊断标题"""
        print("[CONFIG] Mimi定制版1.0 完整诊断分析")
        print("=" * 80)
        
    def check_environment(self):
        """检查运行环境"""
        self.logger.info("[SEARCH] 检查运行环境...")
        
        env_info = {
            'python_version': sys.version,
            'platform': platform.platform(),
            'architecture': platform.architecture(),
            'processor': platform.processor(),
            'memory': self._get_memory_info(),
            'current_dir': os.getcwd(),
            'gpu_available': self._check_gpu()
        }
        
        self.results['environment'] = env_info
        self.logger.info("[OK] 环境检查完成")
        
    def _get_memory_info(self):
        """获取内存信息"""
        try:
            import psutil
            mem = psutil.virtual_memory()
            return f"{mem.total // (1024**3)}GB total, {mem.available // (1024**3)}GB available"
        except:
            return "未知"
            
    def _check_gpu(self):
        """检查GPU可用性"""
        try:
            import torch
            if torch.cuda.is_available():
                gpu_count = torch.cuda.device_count()
                gpu_name = torch.cuda.get_device_name(0) if gpu_count > 0 else "未知"
                return f"CUDA可用 - {gpu_count}个GPU ({gpu_name})"
            else:
                return "CUDA不可用"
        except:
            return "PyTorch未安装"
    
    def check_dependencies(self):
        """检查Python包依赖"""
        self.logger.info("[SEARCH] 检查Python包依赖...")
        
        # 核心依赖包
        core_packages = [
            # GUI框架
            ('PySide6', 'GUI框架'),
            # 数值计算
            ('numpy', '数值计算'),
            ('requests', 'HTTP请求'),
            # 音频处理
            ('pydub', '音频处理'),
            ('soundfile', '音频文件处理'),
            # 视频处理
            ('opencv-python', '视频处理'),
            ('pillow', '图像处理'),
            # AI模型
            ('openai-whisper', '语音识别'),
            ('faster-whisper', '快速语音识别'),
            ('torch', 'PyTorch框架'),
            ('torchaudio', '音频深度学习'),
            ('librosa', '音频分析'),
            # TTS引擎
            ('edge-tts', 'Edge文本转语音'),
            ('gtts', 'Google文本转语音'),
            ('azure-cognitiveservices-speech', 'Azure语音服务'),
            # 文本处理
            ('zhconv', '中文简繁转换'),
            ('langdetect', '语言检测')
        ]
        
        installed_count = 0
        total_count = len(core_packages)
        
        for package_name, description in core_packages:
            try:
                # 特殊处理opencv-python
                if package_name == 'opencv-python':
                    import cv2
                    version = cv2.__version__
                # 特殊处理azure包
                elif package_name == 'azure-cognitiveservices-speech':
                    import azure.cognitiveservices.speech
                    version = azure.cognitiveservices.speech.__version__
                else:
                    module = importlib.import_module(package_name.replace('-', '_'))
                    version = getattr(module, '__version__', 'unknown')
                
                self.logger.info(f"[OK] {package_name} ({description}) - v{version}")
                installed_count += 1
                
            except ImportError as e:
                self.logger.error(f"[ERROR] {package_name} ({description}) - 未安装")
                self.results['errors'].append(f"dependencies: [ERROR] {package_name} ({description}) - 未安装")
            except Exception as e:
                self.logger.warning(f"[WARN] {package_name} ({description}) - 检查失败: {e}")
                
        completion_rate = (installed_count / total_count) * 100
        self.logger.info(f"[STATS] 依赖完成度: {completion_rate:.1f}% ({installed_count}/{total_count})")
        self.results['dependencies'] = {
            'completion_rate': completion_rate,
            'installed': installed_count,
            'total': total_count
        }
        
    def check_modules(self):
        """检查VideoTrans核心模块"""
        self.logger.info("[SEARCH] 检查VideoTrans核心模块...")
        
        core_modules = [
            ('videotrans.configure.config', '配置管理'),
            ('videotrans.task.trans_create', '任务创建'),
            ('videotrans.recognition', '语音识别'),
            ('videotrans.translator', '翻译功能'),
            ('videotrans.tts', '文本转语音'),
            ('videotrans.util.tools', '工具函数'),
            ('videotrans.mainwin', '主窗口'),
            ('videotrans.component', '组件'),
            ('videotrans.separate', '音频分离'),
            ('videotrans.process', '处理流程')
        ]
        
        working_count = 0
        total_count = len(core_modules)
        
        for module_name, description in core_modules:
            try:
                importlib.import_module(module_name)
                self.logger.info(f"[OK] {module_name} ({description})")
                working_count += 1
            except Exception as e:
                self.logger.error(f"[ERROR] {module_name} ({description}) - {e}")
                self.results['errors'].append(f"modules: [ERROR] {module_name} ({description}) - {e}")
                
        completion_rate = (working_count / total_count) * 100
        self.logger.info(f"[STATS] 模块完成度: {completion_rate:.1f}% ({working_count}/{total_count})")
        self.results['modules'] = {
            'completion_rate': completion_rate,
            'working': working_count,
            'total': total_count
        }
        
    def check_functionality(self):
        """检查功能完整性"""
        self.logger.info("[SEARCH] 检查功能完整性...")
        
        checks = [
            ('params.json.example', '配置文件'),
            ('version.json', '配置文件'),
            ('models', '模型目录'),
            ('ffmpeg', 'FFmpeg工具')
        ]
        
        for item, description in checks:
            if item == 'ffmpeg':
                # 检查FFmpeg可用性
                try:
                    result = subprocess.run(['ffmpeg', '-version'], 
                                          capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        self.logger.info(f"[OK] FFmpeg 可用")
                    else:
                        self.logger.warning(f"[WARN] FFmpeg 不可用")
                        self.results['warnings'].append("functionality: [WARN] FFmpeg不可用")
                except:
                    self.logger.warning(f"[WARN] FFmpeg 不可用")
                    self.results['warnings'].append("functionality: [WARN] FFmpeg不可用")
            else:
                path = Path(item)
                if path.exists():
                    if path.is_dir():
                        file_count = len(list(path.glob('*')))
                        self.logger.info(f"[OK] {description} {item} 存在，包含 {file_count} 个文件")
                    else:
                        self.logger.info(f"[OK] {description} {item} 存在")
                else:
                    self.logger.error(f"[ERROR] {description} {item} 不存在")
                    self.results['errors'].append(f"functionality: [ERROR] {description} {item} 不存在")
                    
    def check_performance(self):
        """检查性能优化状态"""
        self.logger.info("[SEARCH] 检查性能优化状态...")
        
        # GPU加速检查
        gpu_status = self._check_gpu()
        if "CUDA可用" in gpu_status:
            self.logger.info(f"[OK] GPU加速可用 - {gpu_status}")
        else:
            self.logger.warning(f"[WARN] GPU加速不可用 - {gpu_status}")
            self.results['warnings'].append(f"performance: [WARN] GPU加速不可用 - {gpu_status}")
            
        # 多处理器配置
        cpu_count = os.cpu_count()
        self.logger.info(f"[OK] 多处理器配置: {cpu_count} 核心")
        
    def check_deployment_readiness(self):
        """检查部署就绪状态"""
        self.logger.info("[SEARCH] 检查部署就绪状态...")
        
        required_files = [
            'sp.py',
            'requirements.txt',
            'videotrans/__init__.py'
        ]
        
        for file_path in required_files:
            if Path(file_path).exists():
                self.logger.info(f"[OK] 必要文件 {file_path} 存在")
            else:
                self.logger.error(f"[ERROR] 必要文件 {file_path} 缺失")
                self.results['errors'].append(f"deployment: [ERROR] 必要文件 {file_path} 缺失")
                
    def generate_completion_assessment(self):
        """生成完成度评估"""
        self.logger.info("[STATS] 生成完成度评估...")
        
        # 权重分配
        weights = {
            'dependencies': 0.30,  # 依赖项 30%
            'modules': 0.40,       # 核心模块 40%
            'functionality': 0.30  # 功能完整性 30%
        }
        
        # 计算各项完成度
        dep_score = self.results['dependencies'].get('completion_rate', 0)
        mod_score = self.results['modules'].get('completion_rate', 0)
        func_score = 100 if len([e for e in self.results['errors'] if 'functionality' in e]) == 0 else 80
        
        # 加权平均
        overall_score = (
            dep_score * weights['dependencies'] +
            mod_score * weights['modules'] +
            func_score * weights['functionality']
        )
        
        return overall_score
        
    def generate_suggestions(self):
        """生成优化建议"""
        suggestions = []
        
        # GPU加速建议
        if any("GPU加速不可用" in w for w in self.results['warnings']):
            suggestions.append("[AIM] [MEDIUM] GPU加速: 配置GPU加速以提高语音识别和TTS性能")
            
        # 部署优化建议
        suggestions.append("[AIM] [MEDIUM] 部署优化: 创建一键部署包，包含所有依赖和模型文件")
        
        # GUI优化建议
        suggestions.append("[AIM] [LOW] GUI优化: 添加底部调试信息显示，改进界面布局")
        
        return suggestions
        
    def analyze_previous_85_percent(self):
        """分析之前85%完成度的原因"""
        reasons = []
        
        if any("GPU加速不可用" in w for w in self.results['warnings']):
            reasons.append("GPU加速未配置或不可用，影响性能表现")
            
        if self.results['dependencies']['completion_rate'] < 100:
            reasons.append("部分依赖包未完全安装")
            
        if self.results['modules']['completion_rate'] < 100:
            reasons.append("部分核心模块存在问题")
            
        return reasons
        
    def run_full_diagnosis(self):
        """运行完整诊断"""
        self.print_header()
        
        # 执行各项检查
        self.check_environment()
        self.check_dependencies()
        self.check_modules()
        self.check_functionality()
        self.check_performance()
        self.check_deployment_readiness()
        
        # 生成评估结果
        overall_score = self.generate_completion_assessment()
        suggestions = self.generate_suggestions()
        reasons_85 = self.analyze_previous_85_percent()
        
        # 计算耗时
        duration = time.time() - self.start_time
        
        # 打印总结报告
        print("\n" + "=" * 80)
        print("[STATS] 诊断报告总结")
        print("=" * 80)
        print(f"⏱️  诊断耗时: {duration:.2f} 秒")
        print(f"[CHART] 总体完成度: {overall_score:.1f}%")
        print()
        print(f"[PACKAGE] 依赖状态: {self.results['dependencies']['installed']}/{self.results['dependencies']['total']} 已安装 ({self.results['dependencies']['completion_rate']:.1f}%)")
        print(f"🧩 模块状态: {self.results['modules']['working']}/{self.results['modules']['total']} 工作正常 ({self.results['modules']['completion_rate']:.1f}%)")
        
        # 错误信息
        if self.results['errors']:
            print(f"\n[ERROR] 错误 ({len(self.results['errors'])}):")
            for error in self.results['errors']:
                print(f"   • {error}")
                
        # 警告信息
        if self.results['warnings']:
            print(f"\n[WARN]  警告 ({len(self.results['warnings'])}):")
            for warning in self.results['warnings']:
                print(f"   • {warning}")
        
        # 优化建议
        print(f"\n[TIP] 改进建议:")
        for suggestion in suggestions:
            print(f"   {suggestion}")
            
        # 85%原因分析
        if reasons_85:
            print(f"\n[SEARCH] 之前85%完成度的原因分析:")
            for reason in reasons_85:
                print(f"   • {reason}")
        
        # 保存详细报告
        report_data = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'duration': duration,
            'overall_score': overall_score,
            'results': self.results,
            'suggestions': suggestions,
            'reasons_85_percent': reasons_85
        }
        
        with open('diagnostic_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
            
        print("\n" + "=" * 80)
        print("📄 完整诊断报告已保存到 diagnostic_report.json")
        
        return overall_score

if __name__ == "__main__":
    diagnostic = MimiDiagnostic()
    score = diagnostic.run_full_diagnosis() 