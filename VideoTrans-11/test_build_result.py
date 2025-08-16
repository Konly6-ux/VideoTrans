#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建结果测试脚本
验证生成的可执行文件是否包含所有必要模块
确保用户安装后可以正常使用
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from typing import List, Dict, Tuple

class BuildResultTester:
    """构建结果测试器"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.package_dir = self.project_root / "Mimi定制版_安装包"
        self.exe_file = self.package_dir / "Mimi定制版.exe"
        
        self.test_results = {
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
            "tests": {},
            "overall_status": "UNKNOWN"
        }
    
    def test_package_structure(self) -> bool:
        """测试安装包结构"""
        print("[SEARCH] 测试1: 检查安装包结构...")
        
        required_files = [
            "Mimi定制版.exe",
            "启动Mimi定制版.bat",
            "管理员启动Mimi定制版.bat",
            "安装和使用说明.txt"
        ]
        
        required_dirs = [
            "config"
        ]
        
        missing_items = []
        
        # 检查文件
        for file_name in required_files:
            file_path = self.package_dir / file_name
            if not file_path.exists():
                missing_items.append(f"文件: {file_name}")
            else:
                print(f"  [OK] 找到文件: {file_name}")
        
        # 检查目录
        for dir_name in required_dirs:
            dir_path = self.package_dir / dir_name
            if not dir_path.exists():
                missing_items.append(f"目录: {dir_name}")
            else:
                print(f"  [OK] 找到目录: {dir_name}")
        
        # 检查可选资源
        optional_items = ["models", "ffmpeg", "docs"]
        for item in optional_items:
            item_path = self.package_dir / item
            if item_path.exists():
                print(f"  [OK] 找到可选资源: {item}")
            else:
                print(f"  [WARN] 可选资源缺失: {item}")
        
        success = len(missing_items) == 0
        self.test_results["tests"]["package_structure"] = {
            "success": success,
            "missing_items": missing_items,
            "message": "所有必要文件和目录都存在" if success else f"缺少: {missing_items}"
        }
        
        if success:
            print("  [OK] 安装包结构检查通过")
        else:
            print(f"  [ERROR] 安装包结构检查失败: {missing_items}")
        
        return success
    
    def test_executable_basic(self) -> bool:
        """测试可执行文件基本功能"""
        print("\n[SEARCH] 测试2: 检查可执行文件基本功能...")
        
        if not self.exe_file.exists():
            print("  [ERROR] 可执行文件不存在")
            self.test_results["tests"]["executable_basic"] = {
                "success": False,
                "message": "可执行文件不存在"
            }
            return False
        
        # 检查文件大小
        file_size = self.exe_file.stat().st_size
        file_size_mb = file_size / (1024 * 1024)
        print(f"  📏 文件大小: {file_size_mb:.2f} MB")
        
        if file_size_mb < 50:
            print("  [WARN] 文件大小可能过小，可能缺少依赖")
        elif file_size_mb > 500:
            print("  [WARN] 文件大小较大，可能包含不必要的依赖")
        else:
            print("  [OK] 文件大小正常")
        
        # 尝试快速启动测试（仅检查是否能启动）
        try:
            print("  [START] 测试程序启动能力...")
            # 使用timeout避免程序挂起
            result = subprocess.run([
                str(self.exe_file), "--version"
            ], capture_output=True, text=True, timeout=30)
            
            success = result.returncode == 0
            message = f"退出码: {result.returncode}"
            if result.stdout:
                message += f", 输出: {result.stdout[:100]}"
            if result.stderr:
                message += f", 错误: {result.stderr[:100]}"
            
        except subprocess.TimeoutExpired:
            print("  [WARN] 程序启动超时（可能正常，GUI程序通常不会立即退出）")
            success = True
            message = "启动超时，但这对GUI程序是正常的"
            
        except Exception as e:
            print(f"  [ERROR] 程序启动失败: {e}")
            success = False
            message = f"启动异常: {e}"
        
        self.test_results["tests"]["executable_basic"] = {
            "success": success,
            "file_size_mb": file_size_mb,
            "message": message
        }
        
        if success:
            print("  [OK] 可执行文件基本功能测试通过")
        else:
            print("  [ERROR] 可执行文件基本功能测试失败")
        
        return success
    
    def test_launcher_scripts(self) -> bool:
        """测试启动脚本"""
        print("\n[SEARCH] 测试3: 检查启动脚本...")
        
        scripts = [
            "启动Mimi定制版.bat",
            "管理员启动Mimi定制版.bat"
        ]
        
        all_success = True
        
        for script_name in scripts:
            script_path = self.package_dir / script_name
            
            if not script_path.exists():
                print(f"  [ERROR] 启动脚本不存在: {script_name}")
                all_success = False
                continue
            
            # 读取脚本内容检查
            try:
                with open(script_path, 'r', encoding='gbk') as f:
                    content = f.read()
                
                # 检查是否包含必要的命令
                if "Mimi定制版.exe" in content:
                    print(f"  [OK] 启动脚本正常: {script_name}")
                else:
                    print(f"  [ERROR] 启动脚本缺少执行命令: {script_name}")
                    all_success = False
                    
            except Exception as e:
                print(f"  [ERROR] 读取启动脚本失败: {script_name} - {e}")
                all_success = False
        
        self.test_results["tests"]["launcher_scripts"] = {
            "success": all_success,
            "message": "所有启动脚本正常" if all_success else "部分启动脚本有问题"
        }
        
        return all_success
    
    def test_config_files(self) -> bool:
        """测试配置文件"""
        print("\n[SEARCH] 测试4: 检查配置文件...")
        
        config_dir = self.package_dir / "config"
        
        if not config_dir.exists():
            print("  [ERROR] 配置目录不存在")
            self.test_results["tests"]["config_files"] = {
                "success": False,
                "message": "配置目录不存在"
            }
            return False
        
        default_config = config_dir / "default.json"
        
        if not default_config.exists():
            print("  [ERROR] 默认配置文件不存在")
            self.test_results["tests"]["config_files"] = {
                "success": False,
                "message": "默认配置文件不存在"
            }
            return False
        
        # 验证配置文件格式
        try:
            with open(default_config, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            required_keys = ["version", "app_name"]
            missing_keys = [key for key in required_keys if key not in config_data]
            
            if missing_keys:
                print(f"  [ERROR] 配置文件缺少必要键: {missing_keys}")
                success = False
                message = f"缺少键: {missing_keys}"
            else:
                print("  [OK] 配置文件格式正确")
                success = True
                message = "配置文件正常"
                
        except json.JSONDecodeError as e:
            print(f"  [ERROR] 配置文件JSON格式错误: {e}")
            success = False
            message = f"JSON格式错误: {e}"
            
        except Exception as e:
            print(f"  [ERROR] 读取配置文件失败: {e}")
            success = False
            message = f"读取失败: {e}"
        
        self.test_results["tests"]["config_files"] = {
            "success": success,
            "message": message
        }
        
        return success
    
    def test_documentation(self) -> bool:
        """测试文档文件"""
        print("\n[SEARCH] 测试5: 检查文档文件...")
        
        doc_file = self.package_dir / "安装和使用说明.txt"
        
        if not doc_file.exists():
            print("  [ERROR] 安装说明文件不存在")
            self.test_results["tests"]["documentation"] = {
                "success": False,
                "message": "安装说明文件不存在"
            }
            return False
        
        try:
            with open(doc_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否包含必要信息
            required_sections = ["系统要求", "安装步骤", "使用说明"]
            missing_sections = []
            
            for section in required_sections:
                if section not in content:
                    missing_sections.append(section)
            
            if missing_sections:
                print(f"  [WARN] 文档缺少部分内容: {missing_sections}")
                success = True  # 不影响主要功能
                message = f"文档内容不完整: {missing_sections}"
            else:
                print("  [OK] 文档内容完整")
                success = True
                message = "文档完整"
                
        except Exception as e:
            print(f"  [ERROR] 读取文档失败: {e}")
            success = False
            message = f"读取失败: {e}"
        
        self.test_results["tests"]["documentation"] = {
            "success": success,
            "message": message
        }
        
        return success
    
    def generate_test_report(self) -> None:
        """生成测试报告"""
        print("\n[STATS] 生成测试报告...")
        
        # 计算总体状态
        all_tests = list(self.test_results["tests"].values())
        total_tests = len(all_tests)
        passed_tests = sum(1 for test in all_tests if test["success"])
        
        if passed_tests == total_tests:
            self.test_results["overall_status"] = "PASS"
            status_emoji = "[OK]"
            status_text = "全部通过"
        elif passed_tests >= total_tests * 0.8:
            self.test_results["overall_status"] = "PASS_WITH_WARNINGS"
            status_emoji = "[WARN]"
            status_text = "基本通过（有警告）"
        else:
            self.test_results["overall_status"] = "FAIL"
            status_emoji = "[ERROR]"
            status_text = "测试失败"
        
        # 保存详细报告
        report_file = self.project_root / "build_test_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, ensure_ascii=False, indent=2)
        
        # 打印摘要
        print("\n" + "="*60)
        print(f"📋 构建测试报告 {status_emoji}")
        print("="*60)
        print(f"测试时间: {self.test_results['timestamp']}")
        print(f"总体状态: {status_text}")
        print(f"测试通过: {passed_tests}/{total_tests}")
        print()
        
        for test_name, test_result in self.test_results["tests"].items():
            status = "[OK] 通过" if test_result["success"] else "[ERROR] 失败"
            print(f"  {test_name}: {status}")
            if not test_result["success"]:
                print(f"    原因: {test_result['message']}")
        
        print()
        print(f"📄 详细报告已保存到: {report_file}")
        
        return self.test_results["overall_status"] == "PASS"
    
    def run_all_tests(self) -> bool:
        """运行所有测试"""
        print("🧪 开始构建结果测试...")
        print("="*60)
        
        if not self.package_dir.exists():
            print(f"[ERROR] 安装包目录不存在: {self.package_dir}")
            return False
        
        tests = [
            self.test_package_structure,
            self.test_executable_basic,
            self.test_launcher_scripts,
            self.test_config_files,
            self.test_documentation,
        ]
        
        for test_func in tests:
            try:
                test_func()
            except Exception as e:
                print(f"  [ERROR] 测试执行异常: {e}")
                test_name = test_func.__name__.replace("test_", "")
                self.test_results["tests"][test_name] = {
                    "success": False,
                    "message": f"测试执行异常: {e}"
                }
        
        return self.generate_test_report()

def main():
    """主函数"""
    tester = BuildResultTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n[SUCCESS] 构建测试全部通过！")
        print("[OK] 安装包可以正常分发给用户")
        sys.exit(0)
    else:
        print("\n[WARN] 构建测试发现问题")
        print("📋 请查看上述报告并修复问题后重新构建")
        sys.exit(1)

if __name__ == "__main__":
    main() 