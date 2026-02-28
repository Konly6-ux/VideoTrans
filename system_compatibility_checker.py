#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统兼容性检查器
检测不同计算机环境的兼容性问题，确保程序在各种环境下都能正常运行
"""

import os
import sys
import platform
import subprocess
import psutil
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging

class SystemCompatibilityChecker:
    """系统兼容性检查器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.check_results = {}
        self.compatibility_score = 0
        self.total_checks = 0
        
    def check_all_compatibility(self) -> Dict:
        """执行所有兼容性检查"""
        print("🔍 开始系统兼容性检查...")
        
        # 重置结果
        self.check_results = {}
        self.compatibility_score = 0
        self.total_checks = 0
        
        # 1. 基础系统检查
        self._check_basic_system()
        
        # 2. Python环境检查
        self._check_python_environment()
        
        # 3. 依赖库检查
        self._check_dependencies()
        
        # 4. CUDA环境检查
        self._check_cuda_environment()
        
        # 5. FFmpeg检查
        self._check_ffmpeg()
        
        # 6. 磁盘和内存检查
        self._check_system_resources()
        
        # 7. 权限检查
        self._check_permissions()
        
        # 8. 网络环境检查
        self._check_network()
        
        # 计算兼容性分数
        self._calculate_compatibility_score()
        
        # 生成报告
        report = self._generate_compatibility_report()
        
        return report
    
    def _check_basic_system(self):
        """检查基础系统"""
        print("📋 检查基础系统...")
        
        # 操作系统
        os_name = platform.system()
        os_version = platform.version()
        os_arch = platform.architecture()[0]
        
        self.check_results['os'] = {
            'name': os_name,
            'version': os_version,
            'architecture': os_arch,
            'compatible': os_name.lower() in ['windows', 'linux', 'darwin']
        }
        
        # Windows版本检查
        if os_name.lower() == 'windows':
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                    product_name = winreg.QueryValueEx(key, "ProductName")[0]
                    build_number = winreg.QueryValueEx(key, "CurrentBuildNumber")[0]
                
                self.check_results['os']['windows_info'] = {
                    'product_name': product_name,
                    'build_number': build_number,
                    'compatible': int(build_number) >= 19041  # Windows 10 2004+
                }
            except Exception as e:
                self.check_results['os']['windows_info'] = {
                    'error': str(e),
                    'compatible': False
                }
        
        self.total_checks += 1
        if self.check_results['os']['compatible']:
            self.compatibility_score += 1
    
    def _check_python_environment(self):
        """检查Python环境"""
        print("🐍 检查Python环境...")
        
        python_version = sys.version_info
        python_executable = sys.executable
        python_path = os.environ.get('PATH', '')
        
        self.check_results['python'] = {
            'version': f"{python_version.major}.{python_version.minor}.{python_version.micro}",
            'executable': python_executable,
            'path_in_env': python_executable in python_path,
            'compatible': python_version >= (3, 8),
            'encoding': sys.getdefaultencoding(),
            'filesystem_encoding': sys.getfilesystemencoding()
        }
        
        # 检查虚拟环境
        self.check_results['python']['virtual_env'] = {
            'active': hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix),
            'base_prefix': getattr(sys, 'base_prefix', ''),
            'prefix': sys.prefix
        }
        
        self.total_checks += 1
        if self.check_results['python']['compatible']:
            self.compatibility_score += 1
    
    def _check_dependencies(self):
        """检查依赖库"""
        print("📦 检查依赖库...")
        
        required_packages = [
            'torch', 'torchvision', 'torchaudio', 'numpy', 'opencv-python',
            'pydub', 'edge-tts', 'whisper', 'faster-whisper', 'transformers'
        ]
        
        optional_packages = [
            'psutil', 'requests', 'flask', 'sqlalchemy'
        ]
        
        self.check_results['dependencies'] = {
            'required': {},
            'optional': {},
            'missing_required': [],
            'missing_optional': []
        }
        
        # 检查必需包
        for package in required_packages:
            try:
                module = __import__(package.replace('-', '_'))
                version = getattr(module, '__version__', 'unknown')
                self.check_results['dependencies']['required'][package] = {
                    'installed': True,
                    'version': version
                }
            except (ImportError, TypeError, AttributeError, Exception) as e:
                # 捕获所有导入错误，包括模块内部的错误
                self.check_results['dependencies']['required'][package] = {
                    'installed': False,
                    'version': None,
                    'error': str(e)
                }
                self.check_results['dependencies']['missing_required'].append(package)
        
        # 检查可选包
        for package in optional_packages:
            try:
                module = __import__(package.replace('-', '_'))
                version = getattr(module, '__version__', 'unknown')
                self.check_results['dependencies']['optional'][package] = {
                    'installed': True,
                    'version': version
                }
            except (ImportError, TypeError, AttributeError, Exception) as e:
                # 捕获所有导入错误，包括模块内部的错误
                self.check_results['dependencies']['optional'][package] = {
                    'installed': False,
                    'version': None,
                    'error': str(e)
                }
                self.check_results['dependencies']['missing_optional'].append(package)
        
        # 计算依赖兼容性
        required_installed = len([p for p in self.check_results['dependencies']['required'].values() if p['installed']])
        total_required = len(required_packages)
        
        self.check_results['dependencies']['compatibility'] = {
            'required_installed': required_installed,
            'total_required': total_required,
            'compatible': required_installed >= total_required * 0.8  # 80%以上必需包已安装
        }
        
        self.total_checks += 1
        if self.check_results['dependencies']['compatibility']['compatible']:
            self.compatibility_score += 1
    
    def _check_cuda_environment(self):
        """检查CUDA环境"""
        print("🎮 检查CUDA环境...")
        
        self.check_results['cuda'] = {
            'available': False,
            'version': None,
            'gpu_count': 0,
            'gpu_names': [],
            'memory_info': {},
            'compatible': False
        }
        
        try:
            import torch
            
            # 检查PyTorch CUDA支持
            if torch.cuda.is_available():
                self.check_results['cuda']['available'] = True
                self.check_results['cuda']['version'] = torch.version.cuda
                self.check_results['cuda']['gpu_count'] = torch.cuda.device_count()
                
                # 获取GPU信息
                for i in range(torch.cuda.device_count()):
                    try:
                        gpu_name = torch.cuda.get_device_name(i)
                        self.check_results['cuda']['gpu_names'].append(gpu_name)
                        
                        # 获取显存信息
                        memory_info = torch.cuda.mem_get_info(i)
                        self.check_results['cuda']['memory_info'][f'gpu_{i}'] = {
                            'free_mb': memory_info[0] // (1024**2),
                            'total_mb': memory_info[1] // (1024**2)
                        }
                    except Exception as e:
                        self.check_results['cuda']['gpu_names'].append(f"GPU_{i} (Error: {e})")
                
                # 检查CUDA兼容性
                cuda_version = torch.version.cuda
                if cuda_version and isinstance(cuda_version, str):
                    try:
                        major_version = int(cuda_version.split('.')[0])
                        self.check_results['cuda']['compatible'] = major_version >= 10  # CUDA 10.0+
                    except (ValueError, IndexError):
                        self.check_results['cuda']['compatible'] = False
                else:
                    self.check_results['cuda']['compatible'] = False
                
        except ImportError:
            self.check_results['cuda']['error'] = "PyTorch未安装"
        except Exception as e:
            self.check_results['cuda']['error'] = str(e)
        
        self.total_checks += 1
        if self.check_results['cuda']['compatible']:
            self.compatibility_score += 1
    
    def _check_ffmpeg(self):
        """检查FFmpeg"""
        print("🎬 检查FFmpeg...")
        
        self.check_results['ffmpeg'] = {
            'available': False,
            'version': None,
            'path': None,
            'compatible': False
        }
        
        # 检查系统PATH中的FFmpeg
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self.check_results['ffmpeg']['available'] = True
                self.check_results['ffmpeg']['path'] = 'system_path'
                
                # 提取版本信息
                version_line = result.stdout.split('\n')[0]
                self.check_results['ffmpeg']['version'] = version_line
                self.check_results['ffmpeg']['compatible'] = True
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        # 检查本地FFmpeg
        local_ffmpeg_paths = [
            Path("ffmpeg/ffmpeg.exe"),
            Path("ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe"),
            Path("ffmpeg.exe")
        ]
        
        for ffmpeg_path in local_ffmpeg_paths:
            if ffmpeg_path.exists():
                try:
                    result = subprocess.run([str(ffmpeg_path), '-version'], 
                                          capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        self.check_results['ffmpeg']['available'] = True
                        self.check_results['ffmpeg']['path'] = str(ffmpeg_path)
                        
                        # 提取版本信息
                        version_line = result.stdout.split('\n')[0]
                        self.check_results['ffmpeg']['version'] = version_line
                        self.check_results['ffmpeg']['compatible'] = True
                        break
                except (subprocess.TimeoutExpired, Exception):
                    continue
        
        self.total_checks += 1
        if self.check_results['ffmpeg']['compatible']:
            self.compatibility_score += 1
    
    def _check_system_resources(self):
        """检查系统资源"""
        print("💾 检查系统资源...")
        
        try:
            # 内存检查
            memory = psutil.virtual_memory()
            memory_gb = memory.total // (1024**3)
            
            # 磁盘检查
            current_disk = psutil.disk_usage('.')
            free_gb = current_disk.free // (1024**3)
            
            # CPU检查
            cpu_count = psutil.cpu_count()
            cpu_percent = psutil.cpu_percent(interval=1)
            
            self.check_results['resources'] = {
                'memory': {
                    'total_gb': memory_gb,
                    'available_gb': memory.available // (1024**3),
                    'percent_used': memory.percent,
                    'compatible': memory_gb >= 4  # 至少4GB内存
                },
                'disk': {
                    'free_gb': free_gb,
                    'total_gb': current_disk.total // (1024**3),
                    'percent_used': (current_disk.used / current_disk.total) * 100,
                    'compatible': free_gb >= 2  # 至少2GB可用空间
                },
                'cpu': {
                    'count': cpu_count,
                    'usage_percent': cpu_percent,
                    'compatible': cpu_count >= 2  # 至少2核CPU
                }
            }
            
            # 计算资源兼容性
            resource_compatible = (
                self.check_results['resources']['memory']['compatible'] and
                self.check_results['resources']['disk']['compatible'] and
                self.check_results['resources']['cpu']['compatible']
            )
            
            self.check_results['resources']['compatible'] = resource_compatible
            
        except Exception as e:
            self.check_results['resources'] = {
                'error': str(e),
                'compatible': False
            }
        
        self.total_checks += 1
        if self.check_results['resources'].get('compatible', False):
            self.compatibility_score += 1
    
    def _check_permissions(self):
        """检查权限"""
        print("🔐 检查权限...")
        
        self.check_results['permissions'] = {
            'current_dir_writable': False,
            'temp_dir_writable': False,
            'admin_rights': False,
            'compatible': False
        }
        
        try:
            # 检查当前目录写入权限
            test_file = Path("test_write_permission.tmp")
            try:
                test_file.write_text("test")
                test_file.unlink()
                self.check_results['permissions']['current_dir_writable'] = True
            except Exception:
                pass
            
            # 检查临时目录写入权限
            import tempfile
            try:
                temp_dir = tempfile.mkdtemp()
                test_file = Path(temp_dir) / "test.tmp"
                test_file.write_text("test")
                test_file.unlink()
                os.rmdir(temp_dir)
                self.check_results['permissions']['temp_dir_writable'] = True
            except Exception:
                pass
            
            # 检查管理员权限（Windows）
            if platform.system().lower() == 'windows':
                try:
                    import ctypes
                    self.check_results['permissions']['admin_rights'] = ctypes.windll.shell32.IsUserAnAdmin()
                except Exception:
                    pass
            
            # 计算权限兼容性
            self.check_results['permissions']['compatible'] = (
                self.check_results['permissions']['current_dir_writable'] and
                self.check_results['permissions']['temp_dir_writable']
            )
            
        except Exception as e:
            self.check_results['permissions']['error'] = str(e)
        
        self.total_checks += 1
        if self.check_results['permissions']['compatible']:
            self.compatibility_score += 1
    
    def _check_network(self):
        """检查网络环境"""
        print("🌐 检查网络环境...")
        
        self.check_results['network'] = {
            'internet_accessible': False,
            'proxy_configured': False,
            'compatible': False
        }
        
        try:
            # 检查网络连接
            import urllib.request
            try:
                urllib.request.urlopen('http://www.baidu.com', timeout=5)
                self.check_results['network']['internet_accessible'] = True
            except Exception:
                pass
            
            # 检查代理配置
            proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']
            for var in proxy_vars:
                if os.environ.get(var):
                    self.check_results['network']['proxy_configured'] = True
                    break
            
            # 计算网络兼容性
            self.check_results['network']['compatible'] = (
                self.check_results['network']['internet_accessible'] or
                self.check_results['network']['proxy_configured']
            )
            
        except Exception as e:
            self.check_results['network']['error'] = str(e)
        
        self.total_checks += 1
        if self.check_results['network']['compatible']:
            self.compatibility_score += 1
    
    def _calculate_compatibility_score(self):
        """计算兼容性分数"""
        if self.total_checks > 0:
            self.compatibility_score = (self.compatibility_score / self.total_checks) * 100
        else:
            self.compatibility_score = 0
    
    def _generate_compatibility_report(self) -> Dict:
        """生成兼容性报告"""
        report = {
            'timestamp': str(Path().cwd()),
            'system_info': {
                'platform': platform.platform(),
                'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
                'executable': sys.executable
            },
            'compatibility_score': round(self.compatibility_score, 2),
            'total_checks': self.total_checks,
            'check_results': self.check_results,
            'recommendations': self._generate_recommendations(),
            'compatibility_level': self._get_compatibility_level()
        }
        
        return report
    
    def _generate_recommendations(self) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        # 系统建议
        if not self.check_results.get('os', {}).get('compatible', True):
            recommendations.append("建议升级到Windows 10 2004或更高版本")
        
        # Python建议
        python_check = self.check_results.get('python', {})
        if not python_check.get('compatible', True):
            recommendations.append("建议升级到Python 3.8或更高版本")
        
        # 依赖建议
        deps_check = self.check_results.get('dependencies', {})
        missing_required = deps_check.get('missing_required', [])
        if missing_required:
            recommendations.append(f"需要安装缺失的必需包: {', '.join(missing_required)}")
        
        # CUDA建议
        cuda_check = self.check_results.get('cuda', {})
        if not cuda_check.get('compatible', False):
            if cuda_check.get('available', False):
                recommendations.append("CUDA版本过低，建议升级到CUDA 10.0或更高版本")
            else:
                recommendations.append("CUDA不可用，建议安装CUDA环境或使用CPU模式")
        
        # FFmpeg建议
        ffmpeg_check = self.check_results.get('ffmpeg', {})
        if not ffmpeg_check.get('compatible', False):
            recommendations.append("FFmpeg不可用，建议安装FFmpeg或使用内置版本")
        
        # 资源建议
        resources_check = self.check_results.get('resources', {})
        if not resources_check.get('compatible', False):
            memory_check = resources_check.get('memory', {})
            disk_check = resources_check.get('disk', {})
            cpu_check = resources_check.get('cpu', {})
            
            if not memory_check.get('compatible', True):
                recommendations.append("内存不足，建议至少4GB内存")
            if not disk_check.get('compatible', True):
                recommendations.append("磁盘空间不足，建议至少2GB可用空间")
            if not cpu_check.get('compatible', True):
                recommendations.append("CPU核心数不足，建议至少2核CPU")
        
        # 权限建议
        permissions_check = self.check_results.get('permissions', {})
        if not permissions_check.get('compatible', False):
            recommendations.append("权限不足，建议以管理员身份运行或检查目录权限")
        
        # 网络建议
        network_check = self.check_results.get('network', {})
        if not network_check.get('compatible', False):
            recommendations.append("网络连接问题，建议检查网络设置或配置代理")
        
        return recommendations
    
    def _get_compatibility_level(self) -> str:
        """获取兼容性等级"""
        if self.compatibility_score >= 90:
            return "优秀"
        elif self.compatibility_score >= 80:
            return "良好"
        elif self.compatibility_score >= 70:
            return "一般"
        elif self.compatibility_score >= 60:
            return "较差"
        else:
            return "不兼容"
    
    def print_report(self, report: Dict):
        """打印兼容性报告"""
        print("\n" + "="*60)
        print("🔍 系统兼容性检查报告")
        print("="*60)
        
        print(f"📊 兼容性分数: {report['compatibility_score']}/100 ({report['compatibility_level']})")
        print(f"🔍 检查项目: {report['total_checks']} 项")
        print(f"🕐 检查时间: {report['timestamp']}")
        
        print(f"\n💻 系统信息:")
        print(f"   平台: {report['system_info']['platform']}")
        print(f"   Python: {report['system_info']['python_version']}")
        
        print(f"\n📋 详细检查结果:")
        
        # 操作系统
        os_check = report['check_results'].get('os', {})
        print(f"   🖥️  操作系统: {'✅' if os_check.get('compatible') else '❌'} {os_check.get('name', 'Unknown')}")
        
        # Python环境
        python_check = report['check_results'].get('python', {})
        print(f"   🐍 Python环境: {'✅' if python_check.get('compatible') else '❌'} {python_check.get('version', 'Unknown')}")
        
        # 依赖库
        deps_check = report['check_results'].get('dependencies', {})
        deps_compat = deps_check.get('compatibility', {})
        print(f"   📦 依赖库: {'✅' if deps_compat.get('compatible') else '❌'} {deps_compat.get('required_installed', 0)}/{deps_compat.get('total_required', 0)}")
        
        # CUDA环境
        cuda_check = report['check_results'].get('cuda', {})
        print(f"   🎮 CUDA环境: {'✅' if cuda_check.get('compatible') else '❌'} {cuda_check.get('version', 'N/A')}")
        
        # FFmpeg
        ffmpeg_check = report['check_results'].get('ffmpeg', {})
        print(f"   🎬 FFmpeg: {'✅' if ffmpeg_check.get('compatible') else '❌'} {ffmpeg_check.get('version', 'N/A')}")
        
        # 系统资源
        resources_check = report['check_results'].get('resources', {})
        print(f"   💾 系统资源: {'✅' if resources_check.get('compatible') else '❌'}")
        
        # 权限
        permissions_check = report['check_results'].get('permissions', {})
        print(f"   🔐 权限: {'✅' if permissions_check.get('compatible') else '❌'}")
        
        # 网络
        network_check = report['check_results'].get('network', {})
        print(f"   🌐 网络: {'✅' if network_check.get('compatible') else '❌'}")
        
        # 改进建议
        if report['recommendations']:
            print(f"\n💡 改进建议:")
            for i, rec in enumerate(report['recommendations'], 1):
                print(f"   {i}. {rec}")
        
        print("\n" + "="*60)
    
    def save_report(self, report: Dict, filename: str = "compatibility_report.json"):
        """保存兼容性报告到文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            print(f"✅ 兼容性报告已保存到: {filename}")
        except Exception as e:
            print(f"❌ 保存报告失败: {e}")

def main():
    """主函数"""
    checker = SystemCompatibilityChecker()
    report = checker.check_all_compatibility()
    checker.print_report(report)
    checker.save_report(report)

if __name__ == "__main__":
    main() 