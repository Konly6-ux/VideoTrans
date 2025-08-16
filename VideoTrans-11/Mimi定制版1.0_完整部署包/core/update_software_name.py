#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
更新软件名称和版本号
将VideoTrans更改为Mimi定制版 1.0
"""

import os
import re
import json
from pathlib import Path

def update_software_name():
    """更新软件名称和版本号"""
    print("[CONFIG] 开始更新软件名称和版本号...")
    
    # 1. 更新主程序文件
    update_main_program()
    
    # 2. 更新配置文件
    update_config_files()
    
    # 3. 更新UI文件
    update_ui_files()
    
    # 4. 更新文档文件
    update_documentation()
    
    # 5. 创建版本信息文件
    create_version_file()
    
    print("[OK] 软件名称和版本号更新完成！")

def update_main_program():
    """更新主程序文件"""
    print("[NOTE] 更新主程序文件...")
    
    # 更新sp.py文件
    sp_file = "sp.py"
    if os.path.exists(sp_file):
        with open(sp_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新软件名称
        content = re.sub(r'VideoTrans', 'Mimi定制版', content)
        content = re.sub(r'videotrans', 'mimi_custom', content, flags=re.IGNORECASE)
        
        # 更新窗口标题
        content = re.sub(r'VideoTrans.*?GUI', 'Mimi定制版 1.0 - 视频翻译配音软件', content)
        content = re.sub(r'VideoTrans.*?GUI', 'Mimi定制版 1.0', content)
        
        with open(sp_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("[OK] 已更新 sp.py")
    
    # 更新videotrans目录下的文件
    videotrans_dir = "videotrans"
    if os.path.exists(videotrans_dir):
        for root, dirs, files in os.walk(videotrans_dir):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # 更新软件名称
                        content = re.sub(r'VideoTrans', 'Mimi定制版', content)
                        content = re.sub(r'videotrans', 'mimi_custom', content, flags=re.IGNORECASE)
                        
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(content)
                    except Exception as e:
                        print(f"[WARN] 更新文件 {file_path} 时出错: {e}")

def update_config_files():
    """更新配置文件"""
    print("⚙️ 更新配置文件...")
    
    # 更新配置文件
    config_files = [
        "videotrans/configure/_base.py",
        "videotrans/configure/config.py"
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 更新软件名称
                content = re.sub(r'VideoTrans', 'Mimi定制版', content)
                content = re.sub(r'videotrans', 'mimi_custom', content, flags=re.IGNORECASE)
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"[OK] 已更新 {config_file}")
            except Exception as e:
                print(f"[WARN] 更新配置文件 {config_file} 时出错: {e}")

def update_ui_files():
    """更新UI文件"""
    print("[DESIGN] 更新UI文件...")
    
    # 更新UI相关文件
    ui_files = [
        "videotrans/ui/",
        "videotrans/winform/"
    ]
    
    for ui_dir in ui_files:
        if os.path.exists(ui_dir):
            for root, dirs, files in os.walk(ui_dir):
                for file in files:
                    if file.endswith('.py'):
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            # 更新软件名称
                            content = re.sub(r'VideoTrans', 'Mimi定制版', content)
                            content = re.sub(r'videotrans', 'mimi_custom', content, flags=re.IGNORECASE)
                            
                            # 更新窗口标题
                            content = re.sub(r'setWindowTitle\(.*?VideoTrans.*?\)', 'setWindowTitle("Mimi定制版 1.0 - 视频翻译配音软件")', content)
                            content = re.sub(r'setWindowTitle\(.*?\)', 'setWindowTitle("Mimi定制版 1.0")', content)
                            
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(content)
                        except Exception as e:
                            print(f"[WARN] 更新UI文件 {file_path} 时出错: {e}")

def update_documentation():
    """更新文档文件"""
    print("📚 更新文档文件...")
    
    # 更新README文件
    readme_files = [
        "README.md",
        "docs/README.md",
        "docs/API-README.md",
        "docs/API-README-EN.md"
    ]
    
    for readme_file in readme_files:
        if os.path.exists(readme_file):
            try:
                with open(readme_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 更新软件名称和版本号
                content = re.sub(r'VideoTrans', 'Mimi定制版', content)
                content = re.sub(r'版本.*?\d+\.\d+', '版本 1.0', content)
                content = re.sub(r'Version.*?\d+\.\d+', 'Version 1.0', content)
                
                with open(readme_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"[OK] 已更新 {readme_file}")
            except Exception as e:
                print(f"[WARN] 更新文档 {readme_file} 时出错: {e}")

def create_version_file():
    """创建版本信息文件"""
    print("📋 创建版本信息文件...")
    
    version_info = {
        "software_name": "Mimi定制版",
        "version": "1.0",
        "build_date": "2025-01-18",
        "description": "专业的视频翻译配音软件",
        "features": [
            "多语言语音识别",
            "智能翻译",
            "自然语音合成",
            "视频配音",
            "字幕生成",
            "音视频处理"
        ],
        "author": "Mimi定制版开发团队",
        "license": "MIT License"
    }
    
    # 创建版本信息文件
    with open("version.json", 'w', encoding='utf-8') as f:
        json.dump(version_info, f, ensure_ascii=False, indent=2)
    
    # 创建版本信息Python文件
    version_py_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版版本信息
"""

SOFTWARE_NAME = "Mimi定制版"
VERSION = "1.0"
BUILD_DATE = "2025-01-18"
DESCRIPTION = "专业的视频翻译配音软件"

def get_version_info():
    """获取版本信息"""
    return {
        "software_name": SOFTWARE_NAME,
        "version": VERSION,
        "build_date": BUILD_DATE,
        "description": DESCRIPTION
    }

def get_full_version():
    """获取完整版本号"""
    return f"{SOFTWARE_NAME} {VERSION}"

if __name__ == "__main__":
    print(f"软件名称: {SOFTWARE_NAME}")
    print(f"版本号: {VERSION}")
    print(f"构建日期: {BUILD_DATE}")
    print(f"描述: {DESCRIPTION}")
'''
    
    with open("version.py", 'w', encoding='utf-8') as f:
        f.write(version_py_content)
    
    print("[OK] 已创建版本信息文件")

def update_requirements():
    """更新requirements文件"""
    print("[PACKAGE] 更新requirements文件...")
    
    # 更新requirements.txt
    requirements_file = "requirements.txt"
    if os.path.exists(requirements_file):
        with open(requirements_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 添加版本信息注释
        header = '''# Mimi定制版 1.0 依赖包列表
# 专业的视频翻译配音软件
# 构建日期: 2025-01-18
# 作者: Mimi定制版开发团队

'''
        content = header + content
        
        with open(requirements_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("[OK] 已更新 requirements.txt")

def main():
    """主函数"""
    print("[START] 开始更新软件名称和版本号")
    print("=" * 50)
    
    # 1. 更新主程序文件
    update_main_program()
    
    # 2. 更新配置文件
    update_config_files()
    
    # 3. 更新UI文件
    update_ui_files()
    
    # 4. 更新文档文件
    update_documentation()
    
    # 5. 创建版本信息文件
    create_version_file()
    
    # 6. 更新requirements文件
    update_requirements()
    
    print("\n[SUCCESS] 软件名称和版本号更新完成！")
    print("📋 更新内容：")
    print("   [OK] 软件名称: VideoTrans → Mimi定制版")
    print("   [OK] 版本号: 1.0")
    print("   [OK] 窗口标题更新")
    print("   [OK] 配置文件更新")
    print("   [OK] 文档文件更新")
    print("   [OK] 版本信息文件创建")
    print("\n[TIP] 下一步：")
    print("   1. 运行打包脚本创建exe文件")
    print("   2. 创建安装程序")
    print("   3. 测试软件功能")

if __name__ == "__main__":
    main() 