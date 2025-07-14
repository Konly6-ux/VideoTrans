#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 程序诊断分析工具
全面分析程序状态、完成度评估和优化建议
"""

import sys
import os
import importlib
import subprocess
import json
import time
import platform
from typing import Dict, List, Tuple, Any
import threading
import queue

class ProgramDiagnosticTool:
    def __init__(self):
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
        
    def log(self, level: str, message: str, category: str = "general"):
        """记录诊断信息"""
        timestamp = time.strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {level}: {message}"
        print(full_message)
        
        if level.upper() == "ERROR":
            self.results['errors'].append(f"{category}: {message}")
        elif level.upper() == "WARNING":
            self.results['warnings'].append(f"{category}: {message}")
        
    def check_environment(self):
        """检查运行环境"""
        self.log("INFO", "🔍 检查运行环境...", "environment")
        
        try:
            # 基本系统信息
            self.results['environment'] = {
                'python_version': sys.version,
                'platform': platform.platform(),
                'architecture': platform.architecture(),
                'processor': platform.processor(),
                'python_executable': sys.executable,
                'working_directory': os.getcwd(),
                'script_path': __file__ if '__file__' in globals() else 'unknown'
            }
            
            # 内存信息
            try:
                import psutil
                memory = psutil.virtual_memory()
                self.results['environment']['total_memory'] = f"{memory.total / (1024**3):.1f} GB"
                self.results['environment']['available_memory'] = f"{memory.available / (1024**3):.1f} GB"
                self.results['environment']['memory_usage'] = f"{memory.percent}%"
            except ImportError:
                self.log("WARNING", "psutil未安装，无法获取内存信息", "environment")
            
            # 显卡信息
            try:
                import torch
                if torch.cuda.is_available():
                    self.results['environment']['gpu_available'] = True
                    self.results['environment']['gpu_count'] = torch.cuda.device_count()
                    self.results['environment']['gpu_name'] = torch.cuda.get_device_name(0)
                else:
                    self.results['environment']['gpu_available'] = False
            except ImportError:
                self.log("WARNING", "torch未安装，无法检查GPU状态", "environment")
                
            self.log("SUCCESS", "✅ 环境检查完成", "environment")
            
        except Exception as e:
            self.log("ERROR", f"环境检查失败: {e}", "environment")

    def check_dependencies(self):
        """检查Python包依赖"""
        self.log("INFO", "🔍 检查Python包依赖...", "dependencies")
        
        # 核心依赖包
        critical_packages = {
            'PySide6': 'GUI框架',
            'numpy': '数值计算',
            'requests': 'HTTP请求',
            'pydub': '音频处理',
            'soundfile': '音频文件处理',
            'opencv-python': '视频处理',
            'pillow': '图像处理'
        }
        
        # 语音相关
        speech_packages = {
            'openai-whisper': '语音识别',
            'faster-whisper': '快速语音识别', 
            'torch': 'PyTorch框架',
            'torchaudio': '音频深度学习',
            'librosa': '音频分析',
        }
        
        # TTS相关
        tts_packages = {
            'edge-tts': 'Edge文本转语音',
            'gtts': 'Google文本转语音',
            'azure-cognitiveservices-speech': 'Azure语音服务',
        }
        
        # 翻译相关
        translation_packages = {
            'zhconv': '中文简繁转换',
            'langdetect': '语言检测',
        }
        
        all_packages = {
            **critical_packages,
            **speech_packages, 
            **tts_packages,
            **translation_packages
        }
        
        installed = {}
        missing = {}
        
        for package, description in all_packages.items():
            try:
                if package == 'opencv-python':
                    module = importlib.import_module('cv2')
                elif package == 'pillow':
                    module = importlib.import_module('PIL')
                elif package == 'PySide6':
                    module = importlib.import_module('PySide6.QtWidgets')
                elif package == 'openai-whisper':
                    module = importlib.import_module('whisper')
                elif package == 'azure-cognitiveservices-speech':
                    module = importlib.import_module('azure.cognitiveservices.speech')
                else:
                    module = importlib.import_module(package.replace('-', '_'))
                
                version = getattr(module, '__version__', 'unknown')
                installed[package] = {'description': description, 'version': version}
                self.log("SUCCESS", f"✅ {package} ({description}) - v{version}", "dependencies")
                
            except ImportError as e:
                missing[package] = {'description': description, 'error': str(e)}
                self.log("ERROR", f"❌ {package} ({description}) - 缺失", "dependencies")
        
        self.results['dependencies'] = {
            'installed': installed,
            'missing': missing,
            'total_packages': len(all_packages),
            'installed_count': len(installed),
            'missing_count': len(missing)
        }
        
        completion_rate = len(installed) / len(all_packages) * 100
        self.log("INFO", f"📊 依赖完成度: {completion_rate:.1f}% ({len(installed)}/{len(all_packages)})", "dependencies")

    def check_videotrans_modules(self):
        """检查VideoTrans核心模块"""
        self.log("INFO", "🔍 检查VideoTrans核心模块...", "modules")
        
        # 核心模块列表
        core_modules = {
            'videotrans.configure.config': '配置管理',
            'videotrans.task.trans_create': '任务创建',
            'videotrans.recognition': '语音识别',
            'videotrans.translator': '翻译功能',
            'videotrans.tts': '文本转语音',
            'videotrans.util.tools': '工具函数',
            'videotrans.mainwin': '主窗口',
            'videotrans.component': '组件',
            'videotrans.separate': '音频分离',
            'videotrans.process': '处理流程'
        }
        
        working_modules = {}
        broken_modules = {}
        
        for module, description in core_modules.items():
            try:
                importlib.import_module(module)
                working_modules[module] = description
                self.log("SUCCESS", f"✅ {module} ({description})", "modules")
            except ImportError as e:
                broken_modules[module] = {'description': description, 'error': str(e)}
                self.log("ERROR", f"❌ {module} ({description}) - {e}", "modules")
            except Exception as e:
                broken_modules[module] = {'description': description, 'error': str(e)}
                self.log("WARNING", f"⚠️ {module} ({description}) - 加载异常: {e}", "modules")
        
        self.results['modules'] = {
            'working': working_modules,
            'broken': broken_modules,
            'total_modules': len(core_modules),
            'working_count': len(working_modules),
            'broken_count': len(broken_modules)
        }
        
        module_completion = len(working_modules) / len(core_modules) * 100
        self.log("INFO", f"📊 模块完成度: {module_completion:.1f}% ({len(working_modules)}/{len(core_modules)})", "modules")

    def check_functionality(self):
        """检查功能完整性"""
        self.log("INFO", "🔍 检查功能完整性...", "functionality")
        
        functionality_tests = {}
        
        # 检查配置文件
        try:
            config_files = ['params.json.example', 'version.json']
            for config_file in config_files:
                if os.path.exists(config_file):
                    functionality_tests[f'config_{config_file}'] = True
                    self.log("SUCCESS", f"✅ 配置文件 {config_file} 存在", "functionality")
                else:
                    functionality_tests[f'config_{config_file}'] = False
                    self.log("WARNING", f"⚠️ 配置文件 {config_file} 缺失", "functionality")
        except Exception as e:
            self.log("ERROR", f"配置文件检查失败: {e}", "functionality")
            
        # 检查模型目录
        try:
            models_dir = 'models'
            if os.path.exists(models_dir):
                model_files = os.listdir(models_dir)
                functionality_tests['models_directory'] = True
                functionality_tests['model_files_count'] = len(model_files)
                self.log("SUCCESS", f"✅ 模型目录存在，包含 {len(model_files)} 个文件", "functionality")
            else:
                functionality_tests['models_directory'] = False
                self.log("WARNING", "⚠️ 模型目录不存在", "functionality")
        except Exception as e:
            self.log("ERROR", f"模型目录检查失败: {e}", "functionality")
            
        # 检查FFmpeg
        try:
            result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                functionality_tests['ffmpeg'] = True
                self.log("SUCCESS", "✅ FFmpeg 可用", "functionality")
            else:
                functionality_tests['ffmpeg'] = False
                self.log("WARNING", "⚠️ FFmpeg 不可用", "functionality")
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            functionality_tests['ffmpeg'] = False
            self.log("WARNING", f"⚠️ FFmpeg 检查失败: {e}", "functionality")
            
        self.results['functionality'] = functionality_tests

    def check_performance_optimization(self):
        """检查性能优化状态"""
        self.log("INFO", "🔍 检查性能优化状态...", "performance")
        
        optimization_status = {}
        
        # GPU加速检查
        try:
            import torch
            if torch.cuda.is_available():
                optimization_status['gpu_acceleration'] = {
                    'available': True,
                    'device_count': torch.cuda.device_count(),
                    'current_device': torch.cuda.current_device(),
                    'device_name': torch.cuda.get_device_name()
                }
                self.log("SUCCESS", "✅ GPU加速可用", "performance")
            else:
                optimization_status['gpu_acceleration'] = {'available': False, 'reason': 'CUDA不可用'}
                self.log("WARNING", "⚠️ GPU加速不可用 - CUDA不可用", "performance")
        except ImportError:
            optimization_status['gpu_acceleration'] = {'available': False, 'reason': 'PyTorch未安装'}
            self.log("WARNING", "⚠️ GPU加速不可用 - PyTorch未安装", "performance")
            
        # 多线程配置检查
        try:
            import multiprocessing
            optimization_status['multiprocessing'] = {
                'cpu_count': multiprocessing.cpu_count(),
                'start_method': multiprocessing.get_start_method()
            }
            self.log("SUCCESS", f"✅ 多处理器配置: {multiprocessing.cpu_count()} 核心", "performance")
        except Exception as e:
            self.log("WARNING", f"⚠️ 多处理器检查失败: {e}", "performance")
            
        self.results['performance'] = optimization_status

    def check_deployment_readiness(self):
        """检查部署就绪状态"""
        self.log("INFO", "🔍 检查部署就绪状态...", "deployment")
        
        deployment_status = {}
        
        # 检查必要文件
        required_files = [
            'sp.py',  # 主程序
            'requirements.txt',  # 依赖列表
            'videotrans/__init__.py',  # 核心模块
        ]
        
        missing_files = []
        for file in required_files:
            if os.path.exists(file):
                deployment_status[f'file_{file}'] = True
                self.log("SUCCESS", f"✅ 必要文件 {file} 存在", "deployment")
            else:
                deployment_status[f'file_{file}'] = False
                missing_files.append(file)
                self.log("ERROR", f"❌ 必要文件 {file} 缺失", "deployment")
        
        # 检查打包配置
        packaging_files = ['setup.py', 'pyproject.toml', 'requirements_deployment.txt']
        deployment_status['packaging_config'] = any(os.path.exists(f) for f in packaging_files)
        
        self.results['deployment'] = deployment_status

    def generate_completion_assessment(self):
        """生成完成度评估"""
        self.log("INFO", "📊 生成完成度评估...", "assessment")
        
        # 计算各部分完成度
        deps_completion = (self.results['dependencies']['installed_count'] / 
                          self.results['dependencies']['total_packages'] * 100) if self.results['dependencies']['total_packages'] > 0 else 0
        
        modules_completion = (self.results['modules']['working_count'] / 
                             self.results['modules']['total_modules'] * 100) if self.results['modules']['total_modules'] > 0 else 0
        
        functionality_working = sum(1 for v in self.results['functionality'].values() if v is True)
        functionality_total = len(self.results['functionality'])
        func_completion = (functionality_working / functionality_total * 100) if functionality_total > 0 else 0
        
        # 权重计算总体完成度
        total_completion = (
            deps_completion * 0.3 +  # 依赖30%
            modules_completion * 0.4 +  # 模块40%
            func_completion * 0.3  # 功能30%
        )
        
        # 分析为什么之前评估为85%
        self.results['assessment'] = {
            'dependencies_completion': deps_completion,
            'modules_completion': modules_completion,
            'functionality_completion': func_completion,
            'total_completion': total_completion,
            'previous_85_analysis': self._analyze_85_percent_reasons(),
            'improvement_opportunities': self._generate_improvement_suggestions()
        }
        
        return total_completion

    def _analyze_85_percent_reasons(self):
        """分析为什么之前评估为85%的原因"""
        reasons = []
        
        # 检查GPU优化
        if not self.results['performance'].get('gpu_acceleration', {}).get('available', False):
            reasons.append("GPU加速未配置或不可用，影响性能表现")
            
        # 检查模型文件
        if not self.results['functionality'].get('models_directory', False):
            reasons.append("模型目录缺失，语音识别功能无法使用")
            
        # 检查FFmpeg
        if not self.results['functionality'].get('ffmpeg', False):
            reasons.append("FFmpeg不可用，视频处理功能受限")
            
        # 检查依赖完整性
        missing_count = self.results['dependencies']['missing_count']
        if missing_count > 0:
            reasons.append(f"有{missing_count}个关键依赖包缺失")
            
        # 检查部署准备
        if not self.results['deployment'].get('packaging_config', False):
            reasons.append("缺少打包配置，部署准备不足")
            
        return reasons

    def _generate_improvement_suggestions(self):
        """生成改进建议"""
        suggestions = []
        
        # 依赖相关建议
        if self.results['dependencies']['missing_count'] > 0:
            suggestions.append({
                'category': '依赖管理',
                'priority': 'HIGH',
                'suggestion': '自动安装缺失的依赖包，特别是whisper和torch相关包',
                'action': '使用AutoDependencyHandler自动安装所有缺失依赖'
            })
        
        # GPU优化建议
        if not self.results['performance'].get('gpu_acceleration', {}).get('available', False):
            suggestions.append({
                'category': 'GPU加速',
                'priority': 'MEDIUM',
                'suggestion': '配置GPU加速以提高语音识别和TTS性能',
                'action': '安装CUDA版本的PyTorch，配置GPU环境'
            })
        
        # 模型文件建议
        if not self.results['functionality'].get('models_directory', False):
            suggestions.append({
                'category': '模型管理',
                'priority': 'HIGH',
                'suggestion': '自动下载和配置Whisper模型文件',
                'action': '在程序启动时自动下载tiny/base/small模型'
            })
        
        # FFmpeg建议
        if not self.results['functionality'].get('ffmpeg', False):
            suggestions.append({
                'category': '视频处理',
                'priority': 'HIGH',
                'suggestion': '安装和配置FFmpeg以支持完整的视频处理功能',
                'action': '自动下载并配置FFmpeg二进制文件'
            })
        
        # 部署建议
        suggestions.append({
            'category': '部署优化',
            'priority': 'MEDIUM',
            'suggestion': '创建一键部署包，包含所有依赖和模型文件',
            'action': '使用PyInstaller打包，内置离线依赖包'
        })
        
        # GUI优化建议
        suggestions.append({
            'category': 'GUI优化',
            'priority': 'LOW',
            'suggestion': '添加底部调试信息显示，改进界面布局',
            'action': '添加状态栏和调试面板，优化控件布局'
        })
        
        return suggestions

    def run_full_diagnostic(self):
        """运行完整诊断"""
        print("🔧 Mimi定制版1.0 完整诊断分析")
        print("=" * 80)
        
        start_time = time.time()
        
        # 执行所有检查
        self.check_environment()
        self.check_dependencies()
        self.check_videotrans_modules()
        self.check_functionality()
        self.check_performance_optimization()
        self.check_deployment_readiness()
        
        # 生成评估
        completion_rate = self.generate_completion_assessment()
        
        end_time = time.time()
        
        # 生成报告
        self._generate_diagnostic_report(completion_rate, end_time - start_time)
        
        return self.results

    def _generate_diagnostic_report(self, completion_rate: float, duration: float):
        """生成诊断报告"""
        print("\n" + "=" * 80)
        print("📊 诊断报告总结")
        print("=" * 80)
        
        print(f"⏱️  诊断耗时: {duration:.2f} 秒")
        print(f"📈 总体完成度: {completion_rate:.1f}%")
        
        # 状态总结
        print(f"\n📦 依赖状态: {self.results['dependencies']['installed_count']}/{self.results['dependencies']['total_packages']} 已安装 ({self.results['dependencies']['installed_count']/self.results['dependencies']['total_packages']*100:.1f}%)")
        print(f"🧩 模块状态: {self.results['modules']['working_count']}/{self.results['modules']['total_modules']} 工作正常 ({self.results['modules']['working_count']/self.results['modules']['total_modules']*100:.1f}%)")
        
        # 错误和警告
        if self.results['errors']:
            print(f"\n❌ 错误 ({len(self.results['errors'])}):")
            for error in self.results['errors'][:5]:  # 显示前5个
                print(f"   • {error}")
        
        if self.results['warnings']:
            print(f"\n⚠️  警告 ({len(self.results['warnings'])}):")
            for warning in self.results['warnings'][:5]:  # 显示前5个
                print(f"   • {warning}")
        
        # 改进建议
        if self.results['assessment']['improvement_opportunities']:
            print(f"\n💡 改进建议:")
            for suggestion in self.results['assessment']['improvement_opportunities'][:3]:
                print(f"   🎯 [{suggestion['priority']}] {suggestion['category']}: {suggestion['suggestion']}")
        
        # 85%分析
        if self.results['assessment']['previous_85_analysis']:
            print(f"\n🔍 之前85%完成度的原因分析:")
            for reason in self.results['assessment']['previous_85_analysis']:
                print(f"   • {reason}")
        
        print("\n" + "=" * 80)

if __name__ == "__main__":
    diagnostic = ProgramDiagnosticTool()
    results = diagnostic.run_full_diagnostic()
    
    # 保存结果到文件
    try:
        with open('diagnostic_report.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print("📄 完整诊断报告已保存到 diagnostic_report.json")
    except Exception as e:
        print(f"❌ 保存报告失败: {e}") 