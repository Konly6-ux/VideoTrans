#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 环境诊断脚本
全面分析系统环境，找出PySide6问题的根本原因
"""

import os
import sys
import platform
import subprocess
import json
from pathlib import Path
import importlib.util

class EnvironmentDiagnosis:
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.results = {
            "system_info": {},
            "python_info": {},
            "pyside6_status": {},
            "dll_issues": {},
            "environment_variables": {},
            "recommendations": []
        }
    
    def check_system_info(self):
        """检查系统信息"""
        print("🔍 检查系统信息...")
        
        self.results["system_info"] = {
            "os": platform.system(),
            "os_version": platform.release(),
            "os_arch": platform.architecture()[0],
            "machine": platform.machine(),
            "processor": platform.processor()
        }
        
        print(f"✅ 操作系统: {self.results['system_info']['os']} {self.results['system_info']['os_version']}")
        print(f"✅ 架构: {self.results['system_info']['os_arch']}")
    
    def check_python_info(self):
        """检查Python信息"""
        print("\n🔍 检查Python环境...")
        
        self.results["python_info"] = {
            "version": sys.version,
            "executable": sys.executable,
            "path": sys.path,
            "platform": sys.platform
        }
        
        print(f"✅ Python版本: {sys.version}")
        print(f"✅ 可执行文件: {sys.executable}")
        print(f"✅ 平台: {sys.platform}")
    
    def check_pyside6_status(self):
        """检查PySide6状态"""
        print("\n🔍 检查PySide6状态...")
        
        pyside6_status = {}
        
        # 检查PySide6包
        try:
            import PySide6
            pyside6_status["package_installed"] = True
            pyside6_status["version"] = PySide6.__version__
            pyside6_status["file_location"] = PySide6.__file__
            print(f"✅ PySide6已安装: {PySide6.__version__}")
        except ImportError as e:
            pyside6_status["package_installed"] = False
            pyside6_status["error"] = str(e)
            print(f"❌ PySide6未安装: {e}")
            return
        
        # 检查核心模块
        core_modules = ["QtCore", "QtWidgets", "QtGui"]
        for module in core_modules:
            try:
                module_name = f"PySide6.{module}"
                spec = importlib.util.find_spec(module_name)
                if spec:
                    pyside6_status[f"{module}_available"] = True
                    pyside6_status[f"{module}_location"] = spec.origin
                    print(f"✅ {module} 可用: {spec.origin}")
                else:
                    pyside6_status[f"{module}_available"] = False
                    print(f"❌ {module} 不可用")
            except Exception as e:
                pyside6_status[f"{module}_available"] = False
                pyside6_status[f"{module}_error"] = str(e)
                print(f"❌ {module} 检查失败: {e}")
        
        # 尝试导入关键类
        try:
            from PySide6.QtCore import QThread, Signal
            pyside6_status["qtcore_import_success"] = True
            print("✅ QtCore关键类导入成功")
        except ImportError as e:
            pyside6_status["qtcore_import_success"] = False
            pyside6_status["qtcore_import_error"] = str(e)
            print(f"❌ QtCore关键类导入失败: {e}")
        
        try:
            from PySide6.QtWidgets import QApplication
            pyside6_status["qtwidgets_import_success"] = True
            print("✅ QtWidgets关键类导入成功")
        except ImportError as e:
            pyside6_status["qtwidgets_import_success"] = False
            pyside6_status["qtwidgets_import_error"] = str(e)
            print(f"❌ QtWidgets关键类导入失败: {e}")
        
        self.results["pyside6_status"] = pyside6_status
    
    def check_dll_issues(self):
        """检查DLL问题"""
        print("\n🔍 检查DLL问题...")
        
        dll_issues = {}
        
        if platform.system() == "Windows":
            # 检查Visual C++ Redistributable
            try:
                result = subprocess.run(
                    "reg query \"HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\VisualStudio\\14.0\\VC\\Runtimes\\x64\" /v Version",
                    shell=True, capture_output=True, text=True
                )
                if result.returncode == 0:
                    dll_issues["vc_redist_installed"] = True
                    print("✅ Visual C++ Redistributable已安装")
                else:
                    dll_issues["vc_redist_installed"] = False
                    print("❌ Visual C++ Redistributable未安装")
            except:
                dll_issues["vc_redist_installed"] = False
                print("❌ 无法检查Visual C++ Redistributable")
            
            # 检查系统PATH中的DLL
            system32_path = Path(os.environ.get('SystemRoot', 'C:\\Windows')) / 'System32'
            dll_files = list(system32_path.glob('*.dll'))
            dll_issues["system_dll_count"] = len(dll_files)
            print(f"✅ 系统DLL数量: {len(dll_files)}")
        
        self.results["dll_issues"] = dll_issues
    
    def check_environment_variables(self):
        """检查环境变量"""
        print("\n🔍 检查环境变量...")
        
        env_vars = {}
        important_vars = [
            'PATH', 'PYTHONPATH', 'QT_QPA_PLATFORM_PLUGIN_PATH',
            'QT_PLUGIN_PATH', 'CUDA_VISIBLE_DEVICES', 'CUDA_LAUNCH_BLOCKING'
        ]
        
        for var in important_vars:
            value = os.environ.get(var, '')
            env_vars[var] = value
            if value:
                print(f"✅ {var}: {value}")
            else:
                print(f"⚠️ {var}: 未设置")
        
        self.results["environment_variables"] = env_vars
    
    def generate_recommendations(self):
        """生成修复建议"""
        print("\n💡 生成修复建议...")
        
        recommendations = []
        
        # 基于PySide6状态的建议
        pyside6_status = self.results.get("pyside6_status", {})
        
        if not pyside6_status.get("package_installed", False):
            recommendations.append("立即安装PySide6: pip install PySide6==6.5.3")
        
        if not pyside6_status.get("qtcore_import_success", False):
            recommendations.append("PySide6核心模块损坏，需要重新安装")
        
        # 基于DLL状态的建议
        dll_issues = self.results.get("dll_issues", {})
        if not dll_issues.get("vc_redist_installed", True):
            recommendations.append("安装Visual C++ Redistributable 2015-2022")
        
        # 基于系统状态的建议
        if platform.system() == "Windows":
            recommendations.append("以管理员权限运行修复脚本")
            recommendations.append("检查Windows更新，确保系统库完整")
        
        # 通用建议
        recommendations.extend([
            "清理pip缓存: pip cache purge",
            "升级pip: python -m pip install --upgrade pip",
            "如果问题持续，运行完整依赖安装脚本"
        ])
        
        self.results["recommendations"] = recommendations
        
        for i, rec in enumerate(recommendations, 1):
            print(f"💡 建议{i}: {rec}")
    
    def save_report(self):
        """保存诊断报告"""
        report_file = self.script_dir / "environment_diagnosis_report.json"
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            print(f"\n📄 诊断报告已保存: {report_file}")
        except Exception as e:
            print(f"❌ 保存报告失败: {e}")
    
    def run_diagnosis(self):
        """运行完整诊断"""
        print("🚀 VideoTrans 环境诊断开始")
        print("=" * 50)
        
        try:
            self.check_system_info()
            self.check_python_info()
            self.check_pyside6_status()
            self.check_dll_issues()
            self.check_environment_variables()
            self.generate_recommendations()
            self.save_report()
            
            print("\n🎉 环境诊断完成！")
            print("=" * 50)
            
            # 总结
            total_issues = 0
            if not self.results["pyside6_status"].get("package_installed", False):
                total_issues += 1
            if not self.results["pyside6_status"].get("qtcore_import_success", True):
                total_issues += 1
            if not self.results["dll_issues"].get("vc_redist_installed", True):
                total_issues += 1
            
            if total_issues == 0:
                print("✅ 环境状态良好，未发现明显问题")
            else:
                print(f"⚠️ 发现 {total_issues} 个潜在问题")
                print("请按照上述建议进行修复")
            
            return total_issues == 0
            
        except Exception as e:
            print(f"❌ 诊断过程中发生错误: {e}")
            return False

def main():
    """主函数"""
    print("VideoTrans 环境诊断工具")
    print("此工具将全面分析系统环境，找出问题的根本原因")
    print()
    
    # 创建诊断器并运行
    diagnoser = EnvironmentDiagnosis()
    success = diagnoser.run_diagnosis()
    
    if success:
        print("\n🎉 环境诊断完成，未发现严重问题")
    else:
        print("\n⚠️ 环境诊断完成，发现一些问题")
        print("请查看上述建议进行修复")
    
    input("\n按回车键退出...")

if __name__ == "__main__":
    main()
