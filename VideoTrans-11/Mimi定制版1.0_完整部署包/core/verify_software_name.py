#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证软件名称和版本号
确保所有地方都正确更新为"Mimi定制版 1.0"
"""

import os
import re
import json
from pathlib import Path

def verify_software_name():
    """验证软件名称和版本号"""
    print("[SEARCH] 开始验证软件名称和版本号...")
    
    issues = []
    
    # 1. 检查主程序文件
    issues.extend(check_main_program())
    
    # 2. 检查配置文件
    issues.extend(check_config_files())
    
    # 3. 检查UI文件
    issues.extend(check_ui_files())
    
    # 4. 检查文档文件
    issues.extend(check_documentation())
    
    # 5. 检查版本信息文件
    issues.extend(check_version_files())
    
    # 6. 检查Logo文件
    issues.extend(check_logo_files())
    
    # 7. 检查启动画面
    issues.extend(check_splash_screen())
    
    # 输出结果
    if issues:
        print("\n[ERROR] 发现以下问题：")
        for issue in issues:
            print(f"   {issue}")
        return False
    else:
        print("\n[OK] 所有软件名称和版本号都已正确更新！")
        return True

def check_main_program():
    """检查主程序文件"""
    print("[NOTE] 检查主程序文件...")
    issues = []
    
    # 检查sp.py
    sp_file = "sp.py"
    if os.path.exists(sp_file):
        with open(sp_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否还有VideoTrans
        if 'VideoTrans' in content:
            issues.append(f"sp.py 中仍包含 'VideoTrans'")
        
        # 检查是否包含Mimi定制版
        if 'Mimi定制版' not in content:
            issues.append(f"sp.py 中缺少 'Mimi定制版'")
        
        # 检查版本号
        if '1.0' not in content:
            issues.append(f"sp.py 中缺少版本号 '1.0'")
    
    # 检查videotrans目录
    videotrans_dir = "videotrans"
    if os.path.exists(videotrans_dir):
        for root, dirs, files in os.walk(videotrans_dir):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # 检查是否还有VideoTrans
                        if 'VideoTrans' in content:
                            issues.append(f"{file_path} 中仍包含 'VideoTrans'")
                        
                        # 检查是否包含Mimi定制版
                        if 'Mimi定制版' in content:
                            print(f"[OK] {file_path} 已更新为 Mimi定制版")
                    except Exception as e:
                        issues.append(f"无法读取 {file_path}: {e}")
    
    return issues

def check_config_files():
    """检查配置文件"""
    print("⚙️ 检查配置文件...")
    issues = []
    
    config_files = [
        "videotrans/configure/_base.py",
        "videotrans/configure/config.py"
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if 'VideoTrans' in content:
                    issues.append(f"{config_file} 中仍包含 'VideoTrans'")
                elif 'Mimi定制版' in content:
                    print(f"[OK] {config_file} 已更新为 Mimi定制版")
            except Exception as e:
                issues.append(f"无法读取 {config_file}: {e}")
    
    return issues

def check_ui_files():
    """检查UI文件"""
    print("[DESIGN] 检查UI文件...")
    issues = []
    
    ui_dirs = [
        "videotrans/ui/",
        "videotrans/winform/"
    ]
    
    for ui_dir in ui_dirs:
        if os.path.exists(ui_dir):
            for root, dirs, files in os.walk(ui_dir):
                for file in files:
                    if file.endswith('.py'):
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            if 'VideoTrans' in content:
                                issues.append(f"{file_path} 中仍包含 'VideoTrans'")
                            elif 'Mimi定制版' in content:
                                print(f"[OK] {file_path} 已更新为 Mimi定制版")
                        except Exception as e:
                            issues.append(f"无法读取 {file_path}: {e}")
    
    return issues

def check_documentation():
    """检查文档文件"""
    print("📚 检查文档文件...")
    issues = []
    
    doc_files = [
        "README.md",
        "docs/README.md",
        "docs/API-README.md",
        "docs/API-README-EN.md"
    ]
    
    for doc_file in doc_files:
        if os.path.exists(doc_file):
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if 'VideoTrans' in content:
                    issues.append(f"{doc_file} 中仍包含 'VideoTrans'")
                elif 'Mimi定制版' in content:
                    print(f"[OK] {doc_file} 已更新为 Mimi定制版")
            except Exception as e:
                issues.append(f"无法读取 {doc_file}: {e}")
    
    return issues

def check_version_files():
    """检查版本信息文件"""
    print("📋 检查版本信息文件...")
    issues = []
    
    # 检查version.json
    version_file = "version.json"
    if os.path.exists(version_file):
        try:
            with open(version_file, 'r', encoding='utf-8') as f:
                version_info = json.load(f)
            
            if version_info.get('software_name') != 'Mimi定制版':
                issues.append(f"{version_file} 软件名称不正确: {version_info.get('software_name')}")
            elif version_info.get('version') != '1.0':
                issues.append(f"{version_file} 版本号不正确: {version_info.get('version')}")
            else:
                print(f"[OK] {version_file} 版本信息正确")
        except Exception as e:
            issues.append(f"无法读取 {version_file}: {e}")
    else:
        issues.append(f"缺少 {version_file}")
    
    # 检查version.py
    version_py = "version.py"
    if os.path.exists(version_py):
        try:
            with open(version_py, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if 'Mimi定制版' not in content or '1.0' not in content:
                issues.append(f"{version_py} 版本信息不正确")
            else:
                print(f"[OK] {version_py} 版本信息正确")
        except Exception as e:
            issues.append(f"无法读取 {version_py}: {e}")
    else:
        issues.append(f"缺少 {version_py}")
    
    return issues

def check_logo_files():
    """检查Logo文件"""
    print("[DESIGN] 检查Logo文件...")
    issues = []
    
    logo_files = [
        "logo_icon.png",
        "logo_small.png",
        "logo_medium.png",
        "logo_large.png",
        "logo_banner.png",
        "icon.ico"
    ]
    
    for logo_file in logo_files:
        if os.path.exists(logo_file):
            print(f"[OK] {logo_file} 存在")
        else:
            issues.append(f"缺少 {logo_file}")
    
    return issues

def check_splash_screen():
    """检查启动画面"""
    print("🖼️ 检查启动画面...")
    issues = []
    
    splash_file = "splash_screen.png"
    if os.path.exists(splash_file):
        print(f"[OK] {splash_file} 存在")
    else:
        issues.append(f"缺少 {splash_file}")
    
    return issues

def check_requirements():
    """检查requirements文件"""
    print("[PACKAGE] 检查requirements文件...")
    issues = []
    
    requirements_file = "requirements.txt"
    if os.path.exists(requirements_file):
        try:
            with open(requirements_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if 'Mimi定制版 1.0' not in content:
                issues.append(f"{requirements_file} 缺少版本信息")
            else:
                print(f"[OK] {requirements_file} 已更新版本信息")
        except Exception as e:
            issues.append(f"无法读取 {requirements_file}: {e}")
    
    return issues

def create_summary_report():
    """创建验证总结报告"""
    print("[STATS] 创建验证总结报告...")
    
    report = {
        "software_name": "Mimi定制版",
        "version": "1.0",
        "verification_date": "2025-01-18",
        "status": "验证完成",
        "files_checked": [],
        "issues_found": [],
        "recommendations": []
    }
    
    # 检查所有Python文件
    python_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith('.py') and not file.startswith('.'):
                python_files.append(os.path.join(root, file))
    
    report["files_checked"] = python_files
    
    # 保存报告
    with open("verification_report.json", 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print("[OK] 已创建 verification_report.json")

def main():
    """主函数"""
    print("[SEARCH] 开始验证软件名称和版本号")
    print("=" * 50)
    
    # 1. 验证软件名称和版本号
    success = verify_software_name()
    
    # 2. 检查requirements文件
    issues = check_requirements()
    if issues:
        print("\n[ERROR] Requirements文件问题：")
        for issue in issues:
            print(f"   {issue}")
        success = False
    
    # 3. 创建验证报告
    create_summary_report()
    
    if success:
        print("\n[SUCCESS] 所有验证通过！")
        print("📋 验证结果：")
        print("   [OK] 软件名称: Mimi定制版")
        print("   [OK] 版本号: 1.0")
        print("   [OK] Logo文件: 已创建")
        print("   [OK] 启动画面: 已创建")
        print("   [OK] 版本信息: 已更新")
        print("\n[TIP] 下一步：")
        print("   1. 运行exe打包脚本")
        print("   2. 创建安装程序")
        print("   3. 测试软件功能")
    else:
        print("\n[WARN] 发现一些问题，请先修复后再继续")
        print("[TIP] 建议：")
        print("   1. 运行 update_software_name.py 重新更新")
        print("   2. 检查所有文件是否正确更新")
        print("   3. 重新运行验证脚本")

if __name__ == "__main__":
    main() 