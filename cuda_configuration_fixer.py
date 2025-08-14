#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA配置修复器
修复CUDA配置问题，确保GPU加速在各种环境下都能正常工作
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json

class CudaConfigurationFixer:
    """CUDA配置修复器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.cuda_config = {}
        self.fix_results = {}
        
    def fix_cuda_configuration(self) -> Dict:
        """修复CUDA配置"""
        print("🔧 开始修复CUDA配置...")
        
        # 重置结果
        self.fix_results = {}
        
        # 1. 检测当前CUDA状态
        self._detect_current_cuda_status()
        
        # 2. 修复PyTorch CUDA配置
        self._fix_pytorch_cuda()
        
        # 3. 修复环境变量
        self._fix_environment_variables()
        
        # 4. 修复CUDA工具链
        self._fix_cuda_toolchain()
        
        # 5. 验证修复结果
        self._verify_fix_results()
        
        return self.fix_results
    
    def _detect_current_cuda_status(self):
        """检测当前CUDA状态"""
        print("🔍 检测当前CUDA状态...")
        
        self.cuda_config = {
            'pytorch_cuda_available': False,
            'pytorch_version': None,
            'cuda_version': None,
            'gpu_count': 0,
            'gpu_names': [],
            'environment_variables': {},
            'toolchain_available': False
        }
        
        # 检查PyTorch CUDA支持
        try:
            import torch
            self.cuda_config['pytorch_version'] = torch.__version__
            
            if torch.cuda.is_available():
                self.cuda_config['pytorch_cuda_available'] = True
                self.cuda_config['cuda_version'] = torch.version.cuda
                self.cuda_config['gpu_count'] = torch.cuda.device_count()
                
                for i in range(torch.cuda.device_count()):
                    try:
                        gpu_name = torch.cuda.get_device_name(i)
                        self.cuda_config['gpu_names'].append(gpu_name)
                    except Exception as e:
                        self.cuda_config['gpu_names'].append(f"GPU_{i} (Error: {e})")
                
                print(f"✅ PyTorch CUDA可用: {torch.__version__}")
                print(f"🎮 CUDA版本: {torch.version.cuda}")
                print(f"🎮 GPU数量: {torch.cuda.device_count()}")
                for i, name in enumerate(self.cuda_config['gpu_names']):
                    print(f"   GPU {i}: {name}")
            else:
                print("❌ PyTorch CUDA不可用")
                
        except ImportError:
            print("❌ PyTorch未安装")
        except Exception as e:
            print(f"❌ PyTorch CUDA检测失败: {e}")
        
        # 检查环境变量
        cuda_env_vars = [
            'CUDA_HOME', 'CUDA_PATH', 'CUDA_ROOT', 'CUDA_TOOLKIT_ROOT',
            'CUDA_VISIBLE_DEVICES', 'CUDA_DEVICE_ORDER', 'CUDA_LAUNCH_BLOCKING'
        ]
        
        for var in cuda_env_vars:
            value = os.environ.get(var)
            if value:
                self.cuda_config['environment_variables'][var] = value
        
        # 检查CUDA工具链
        self._check_cuda_toolchain()
    
    def _check_cuda_toolchain(self):
        """检查CUDA工具链"""
        print("🔧 检查CUDA工具链...")
        
        # 检查nvcc
        try:
            result = subprocess.run(['nvcc', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self.cuda_config['toolchain_available'] = True
                print("✅ nvcc可用")
            else:
                print("❌ nvcc不可用")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            print("❌ nvcc未找到")
        
        # 检查本地CUDA目录
        local_cuda_paths = [
            Path("cuda"),
            Path("C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA"),
            Path("C:/CUDA")
        ]
        
        for cuda_path in local_cuda_paths:
            if cuda_path.exists():
                print(f"✅ 找到本地CUDA目录: {cuda_path}")
                break
    
    def _fix_pytorch_cuda(self):
        """修复PyTorch CUDA配置"""
        print("🔧 修复PyTorch CUDA配置...")
        
        if not self.cuda_config['pytorch_cuda_available']:
            print("⚠️ PyTorch CUDA不可用，尝试修复...")
            
            try:
                import torch
                
                # 检查是否是CPU版本
                if '+cpu' in torch.__version__:
                    print("🔄 检测到CPU版本PyTorch，尝试安装GPU版本...")
                    self._install_gpu_pytorch()
                elif '+cu' not in torch.__version__:
                    print("🔄 检测到未知版本PyTorch，尝试安装GPU版本...")
                    self._install_gpu_pytorch()
                else:
                    print("⚠️ PyTorch版本异常，尝试重新安装...")
                    self._install_gpu_pytorch()
                    
            except ImportError:
                print("🔄 PyTorch未安装，安装GPU版本...")
                self._install_gpu_pytorch()
            except Exception as e:
                print(f"❌ PyTorch CUDA修复失败: {e}")
                self.fix_results['pytorch_cuda_fix'] = {
                    'success': False,
                    'error': str(e)
                }
        else:
            print("✅ PyTorch CUDA配置正常，无需修复")
            self.fix_results['pytorch_cuda_fix'] = {
                'success': True,
                'message': '配置正常'
            }
    
    def _install_gpu_pytorch(self):
        """安装GPU版本PyTorch"""
        print("🔄 开始安装GPU版本PyTorch...")
        
        try:
            # 卸载现有版本
            print("🔄 卸载现有PyTorch...")
            subprocess.run([sys.executable, "-m", "pip", "uninstall", "torch", "torchvision", "torchaudio", "-y"], 
                          capture_output=True, text=True)
            
            # 安装GPU版本
            print("🔄 安装PyTorch GPU版本...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", 
                "torch==2.1.0+cu121", "torchvision==0.16.0+cu121", "torchaudio==2.1.0+cu121", 
                "--index-url", "https://download.pytorch.org/whl/cu121", "--no-cache-dir"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ PyTorch GPU版本安装成功")
                
                # 等待安装完成
                import time
                time.sleep(3)
                
                # 验证安装
                self._verify_pytorch_installation()
                
            else:
                print(f"❌ PyTorch GPU版本安装失败: {result.stderr}")
                self.fix_results['pytorch_cuda_fix'] = {
                    'success': False,
                    'error': f"安装失败: {result.stderr}"
                }
                
        except Exception as e:
            print(f"❌ PyTorch安装异常: {e}")
            self.fix_results['pytorch_cuda_fix'] = {
                'success': False,
                'error': str(e)
            }
    
    def _verify_pytorch_installation(self):
        """验证PyTorch安装"""
        print("🔍 验证PyTorch安装...")
        
        try:
            import importlib
            importlib.invalidate_caches()
            
            import torch
            print(f"✅ PyTorch版本: {torch.__version__}")
            
            if torch.cuda.is_available():
                print("✅ CUDA可用")
                print(f"🎮 GPU数量: {torch.cuda.device_count()}")
                
                self.fix_results['pytorch_cuda_fix'] = {
                    'success': True,
                    'message': f"安装成功，版本: {torch.__version__}",
                    'cuda_available': True,
                    'gpu_count': torch.cuda.device_count()
                }
            else:
                print("❌ CUDA仍然不可用")
                self.fix_results['pytorch_cuda_fix'] = {
                    'success': False,
                    'error': '安装后CUDA仍然不可用'
                }
                
        except Exception as e:
            print(f"❌ PyTorch验证失败: {e}")
            self.fix_results['pytorch_cuda_fix'] = {
                'success': False,
                'error': str(e)
            }
    
    def _fix_environment_variables(self):
        """修复环境变量"""
        print("🔧 修复环境变量...")
        
        try:
            # 设置CUDA环境变量
            cuda_vars = {
                'CUDA_DEVICE_ORDER': 'PCI_BUS_ID',
                'CUDA_LAUNCH_BLOCKING': '0',
                'CUDA_CACHE_DISABLE': '0'
            }
            
            for var, value in cuda_vars.items():
                if var not in os.environ:
                    os.environ[var] = value
                    print(f"✅ 设置环境变量: {var}={value}")
            
            # 设置CUDA可见设备
            if 'CUDA_VISIBLE_DEVICES' not in os.environ:
                os.environ['CUDA_VISIBLE_DEVICES'] = '0'
                print("✅ 设置CUDA_VISIBLE_DEVICES=0")
            
            # 设置PyTorch CUDA环境变量
            pytorch_vars = {
                'TORCH_CUDA_ARCH_LIST': '7.5;8.0;8.6',  # 支持常见GPU架构
                'TORCH_CUDA_VERSION': '12.1'
            }
            
            for var, value in pytorch_vars.items():
                if var not in os.environ:
                    os.environ[var] = value
                    print(f"✅ 设置PyTorch环境变量: {var}={value}")
            
            self.fix_results['environment_variables_fix'] = {
                'success': True,
                'message': '环境变量设置完成'
            }
            
        except Exception as e:
            print(f"❌ 环境变量修复失败: {e}")
            self.fix_results['environment_variables_fix'] = {
                'success': False,
                'error': str(e)
            }
    
    def _fix_cuda_toolchain(self):
        """修复CUDA工具链"""
        print("🔧 修复CUDA工具链...")
        
        try:
            # 检查是否需要安装CUDA工具包
            if not self.cuda_config['toolchain_available']:
                print("⚠️ CUDA工具链不可用，尝试修复...")
                
                # 检查本地CUDA安装
                local_cuda_found = self._check_local_cuda_installation()
                
                if local_cuda_found:
                    print("✅ 找到本地CUDA安装")
                    self.fix_results['cuda_toolchain_fix'] = {
                        'success': True,
                        'message': '使用本地CUDA安装'
                    }
                else:
                    print("⚠️ 未找到本地CUDA安装")
                    self.fix_results['cuda_toolchain_fix'] = {
                        'success': False,
                        'message': '需要手动安装CUDA工具包'
                    }
            else:
                print("✅ CUDA工具链正常")
                self.fix_results['cuda_toolchain_fix'] = {
                    'success': True,
                    'message': '工具链正常'
                }
                
        except Exception as e:
            print(f"❌ CUDA工具链修复失败: {e}")
            self.fix_results['cuda_toolchain_fix'] = {
                'success': False,
                'error': str(e)
            }
    
    def _check_local_cuda_installation(self) -> bool:
        """检查本地CUDA安装"""
        print("🔍 检查本地CUDA安装...")
        
        # 常见的CUDA安装路径
        cuda_paths = [
            Path("C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA"),
            Path("C:/CUDA"),
            Path("C:/Program Files/CUDA"),
            Path("cuda"),  # 当前目录下的cuda文件夹
        ]
        
        for cuda_path in cuda_paths:
            if cuda_path.exists():
                print(f"✅ 找到CUDA安装: {cuda_path}")
                
                # 检查bin目录
                bin_path = cuda_path / "bin"
                if bin_path.exists():
                    # 添加到PATH
                    current_path = os.environ.get('PATH', '')
                    if str(bin_path) not in current_path:
                        os.environ['PATH'] = str(bin_path) + os.pathsep + current_path
                        print(f"✅ 已添加CUDA bin目录到PATH: {bin_path}")
                    
                    # 设置CUDA_HOME
                    if 'CUDA_HOME' not in os.environ:
                        os.environ['CUDA_HOME'] = str(cuda_path)
                        print(f"✅ 设置CUDA_HOME: {cuda_path}")
                    
                    return True
        
        return False
    
    def _verify_fix_results(self):
        """验证修复结果"""
        print("🔍 验证修复结果...")
        
        # 重新检测CUDA状态
        self._detect_current_cuda_status()
        
        # 计算修复成功率
        total_fixes = len(self.fix_results)
        successful_fixes = len([r for r in self.fix_results.values() if r.get('success', False)])
        
        if total_fixes > 0:
            success_rate = (successful_fixes / total_fixes) * 100
        else:
            success_rate = 0
        
        self.fix_results['summary'] = {
            'total_fixes': total_fixes,
            'successful_fixes': successful_fixes,
            'success_rate': round(success_rate, 2),
            'cuda_working': self.cuda_config['pytorch_cuda_available']
        }
        
        print(f"📊 修复完成: {successful_fixes}/{total_fixes} 项成功 ({success_rate:.1f}%)")
        
        if self.cuda_config['pytorch_cuda_available']:
            print("✅ CUDA现在可用")
        else:
            print("❌ CUDA仍然不可用")
    
    def get_cuda_usage_guide(self) -> str:
        """获取CUDA使用指南"""
        guide = """
🎮 CUDA使用指南

1. 环境要求:
   - Windows 10/11 (64位)
   - NVIDIA GPU (支持CUDA)
   - CUDA 10.0+ 和 cuDNN 7.0+
   - Python 3.8+

2. 安装步骤:
   a) 安装NVIDIA驱动
   b) 安装CUDA Toolkit
   c) 安装cuDNN
   d) 安装PyTorch GPU版本

3. 验证安装:
   python -c "import torch; print(torch.cuda.is_available())"

4. 常见问题:
   - 如果显示"CUDA不可用"，检查GPU驱动和CUDA安装
   - 如果内存不足，减少batch_size或使用CPU模式
   - 如果版本不匹配，重新安装对应版本的PyTorch

5. 性能优化:
   - 使用float16精度减少显存占用
   - 适当调整batch_size
   - 定期清理GPU缓存: torch.cuda.empty_cache()
"""
        return guide
    
    def print_fix_report(self):
        """打印修复报告"""
        print("\n" + "="*60)
        print("🔧 CUDA配置修复报告")
        print("="*60)
        
        summary = self.fix_results.get('summary', {})
        print(f"📊 修复成功率: {summary.get('success_rate', 0)}%")
        print(f"🔧 修复项目: {summary.get('total_fixes', 0)} 项")
        print(f"✅ 成功修复: {summary.get('successful_fixes', 0)} 项")
        print(f"🎮 CUDA状态: {'✅ 可用' if summary.get('cuda_working') else '❌ 不可用'}")
        
        print(f"\n📋 详细修复结果:")
        
        for fix_name, result in self.fix_results.items():
            if fix_name != 'summary':
                status = "✅" if result.get('success') else "❌"
                message = result.get('message', result.get('error', '未知'))
                print(f"   {status} {fix_name}: {message}")
        
        print("\n" + "="*60)
    
    def save_fix_report(self, filename: str = "cuda_fix_report.json"):
        """保存修复报告"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.fix_results, f, ensure_ascii=False, indent=2)
            print(f"✅ 修复报告已保存到: {filename}")
        except Exception as e:
            print(f"❌ 保存报告失败: {e}")

def main():
    """主函数"""
    fixer = CudaConfigurationFixer()
    fixer.fix_cuda_configuration()
    fixer.print_fix_report()
    fixer.save_fix_report()
    
    # 打印使用指南
    print(fixer.get_cuda_usage_guide())

if __name__ == "__main__":
    main() 