#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复管理工具类定义问题
解决 VideoTransAdmin 类未定义的问题
"""

import os
import shutil
from pathlib import Path

class AdminToolFixer:
    def __init__(self):
        self.project_root = Path.cwd()
        self.admin_tools_gui_path = self.project_root / "admin_tools_gui.py"
        self.admin_tools_path = self.project_root / "admin_tools.py"
        self.dist_admin_tools_gui_path = self.project_root / "dist" / "Mimi定制版2.0_安装包" / "admin_tools_gui.py"
        self.dist_admin_tools_path = self.project_root / "dist" / "Mimi定制版2.0_安装包" / "admin_tools" / "admin_tools_gui.py"
        
    def fix_admin_tools_gui(self):
        """修复admin_tools_gui.py中的类定义问题"""
        print("🔧 修复admin_tools_gui.py中的类定义问题...")
        
        if not self.admin_tools_gui_path.exists():
            print("❌ admin_tools_gui.py 文件不存在")
            return False
            
        # 读取文件内容
        with open(self.admin_tools_gui_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经包含VideoTransAdmin类定义
        if 'class VideoTransAdmin:' in content:
            print("✅ VideoTransAdmin类已存在，无需修复")
            return True
        
        # 从admin_tools.py中提取VideoTransAdmin类
        if not self.admin_tools_path.exists():
            print("❌ admin_tools.py 文件不存在")
            return False
            
        with open(self.admin_tools_path, 'r', encoding='utf-8') as f:
            admin_tools_content = f.read()
        
        # 提取VideoTransAdmin类
        start_marker = 'class VideoTransAdmin:'
        if start_marker not in admin_tools_content:
            print("❌ 在admin_tools.py中未找到VideoTransAdmin类")
            return False
        
        # 找到类的开始和结束
        start_pos = admin_tools_content.find(start_marker)
        if start_pos == -1:
            print("❌ 无法找到VideoTransAdmin类")
            return False
        
        # 找到类的结束位置（通过缩进判断）
        lines = admin_tools_content[start_pos:].split('\n')
        class_lines = []
        base_indent = None
        
        for i, line in enumerate(lines):
            if i == 0:  # 第一行是类定义
                class_lines.append(line)
                continue
                
            if not line.strip():  # 空行
                class_lines.append(line)
                continue
                
            # 计算当前行的缩进
            current_indent = len(line) - len(line.lstrip())
            
            if base_indent is None:
                base_indent = current_indent
                class_lines.append(line)
            elif current_indent >= base_indent:
                class_lines.append(line)
            else:
                # 缩进减少，说明类结束了
                break
        
        video_trans_admin_class = '\n'.join(class_lines)
        
        # 在admin_tools_gui.py中插入VideoTransAdmin类
        # 找到合适的位置插入（在文件开头，在import之后）
        lines = content.split('\n')
        insert_pos = 0
        
        # 找到最后一个import语句的位置
        for i, line in enumerate(lines):
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                insert_pos = i + 1
        
        # 插入VideoTransAdmin类
        lines.insert(insert_pos, '')
        lines.insert(insert_pos + 1, '# VideoTransAdmin类定义')
        lines.insert(insert_pos + 2, video_trans_admin_class)
        lines.insert(insert_pos + 3, '')
        
        # 修复导入语句
        fixed_content = '\n'.join(lines)
        
        # 取消注释VideoTransAdmin的导入
        fixed_content = fixed_content.replace('# from admin_tools import VideoTransAdmin', 'from admin_tools import VideoTransAdmin')
        
        # 写回文件
        with open(self.admin_tools_gui_path, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        
        print("✅ admin_tools_gui.py 修复完成")
        return True
    
    def copy_fixed_files_to_dist(self):
        """将修复后的文件复制到dist目录"""
        print("📁 复制修复后的文件到dist目录...")
        
        # 复制到dist目录
        if self.dist_admin_tools_gui_path.exists():
            shutil.copy2(self.admin_tools_gui_path, self.dist_admin_tools_gui_path)
            print("✅ 复制到 dist/Mimi定制版2.0_安装包/admin_tools_gui.py")
        
        if self.dist_admin_tools_path.exists():
            shutil.copy2(self.admin_tools_gui_path, self.dist_admin_tools_path)
            print("✅ 复制到 dist/Mimi定制版2.0_安装包/admin_tools/admin_tools_gui.py")
        
        return True
    
    def create_standalone_admin_tools_gui(self):
        """创建独立的admin_tools_gui.py，包含所有必要的类"""
        print("🔧 创建独立的admin_tools_gui.py...")
        
        if not self.admin_tools_gui_path.exists():
            print("❌ admin_tools_gui.py 文件不存在")
            return False
            
        # 读取admin_tools_gui.py
        with open(self.admin_tools_gui_path, 'r', encoding='utf-8') as f:
            gui_content = f.read()
        
        # 读取admin_tools.py
        if self.admin_tools_path.exists():
            with open(self.admin_tools_path, 'r', encoding='utf-8') as f:
                admin_tools_content = f.read()
        else:
            print("❌ admin_tools.py 文件不存在")
            return False
        
        # 提取需要的类
        needed_classes = []
        
        # 提取LocalServerManager类
        if 'class LocalServerManager:' in admin_tools_content:
            start_marker = 'class LocalServerManager:'
            start_pos = admin_tools_content.find(start_marker)
            if start_pos != -1:
                lines = admin_tools_content[start_pos:].split('\n')
                class_lines = []
                base_indent = None
                
                for i, line in enumerate(lines):
                    if i == 0:
                        class_lines.append(line)
                        continue
                        
                    if not line.strip():
                        class_lines.append(line)
                        continue
                        
                    current_indent = len(line) - len(line.lstrip())
                    
                    if base_indent is None:
                        base_indent = current_indent
                        class_lines.append(line)
                    elif current_indent >= base_indent:
                        class_lines.append(line)
                    else:
                        break
                
                needed_classes.append('\n'.join(class_lines))
        
        # 提取VideoTransAdmin类
        if 'class VideoTransAdmin:' in admin_tools_content:
            start_marker = 'class VideoTransAdmin:'
            start_pos = admin_tools_content.find(start_marker)
            if start_pos != -1:
                lines = admin_tools_content[start_pos:].split('\n')
                class_lines = []
                base_indent = None
                
                for i, line in enumerate(lines):
                    if i == 0:
                        class_lines.append(line)
                        continue
                        
                    if not line.strip():
                        class_lines.append(line)
                        continue
                        
                    current_indent = len(line) - len(line.lstrip())
                    
                    if base_indent is None:
                        base_indent = current_indent
                        class_lines.append(line)
                    elif current_indent >= base_indent:
                        class_lines.append(line)
                    else:
                        break
                
                needed_classes.append('\n'.join(class_lines))
        
        # 创建独立版本
        standalone_content = gui_content
        
        # 移除admin_tools的导入
        standalone_content = standalone_content.replace('from admin_tools import VideoTransAdmin', '# from admin_tools import VideoTransAdmin')
        standalone_content = standalone_content.replace('import admin_tools', '# import admin_tools')
        
        # 在文件开头插入需要的类
        lines = standalone_content.split('\n')
        insert_pos = 0
        
        # 找到最后一个import语句的位置
        for i, line in enumerate(lines):
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                insert_pos = i + 1
        
        # 插入需要的类
        for i, class_def in enumerate(needed_classes):
            lines.insert(insert_pos + i, '')
            lines.insert(insert_pos + i + 1, f'# 内嵌类定义 {i+1}')
            lines.insert(insert_pos + i + 2, class_def)
        
        standalone_content = '\n'.join(lines)
        
        # 写回文件
        with open(self.admin_tools_gui_path, 'w', encoding='utf-8') as f:
            f.write(standalone_content)
        
        print("✅ 独立版本创建完成")
        return True
    
    def run_fix(self):
        """运行完整修复流程"""
        print("Mimi定制版 2.0 管理工具类定义修复脚本")
        print("=" * 50)
        print("此脚本将解决 VideoTransAdmin 类未定义的问题")
        print("=" * 50)
        
        try:
            # 1. 创建独立版本
            if not self.create_standalone_admin_tools_gui():
                print("❌ 创建独立版本失败")
                return False
            
            # 2. 复制到dist目录
            if not self.copy_fixed_files_to_dist():
                print("❌ 复制文件失败")
                return False
            
            print("\n🎉 修复成功！")
            print("📦 现在可以使用修复后的管理工具了")
            return True
            
        except Exception as e:
            print(f"\n❌ 修复失败: {e}")
            import traceback
            traceback.print_exc()
            return False

def main():
    """主函数"""
    fixer = AdminToolFixer()
    success = fixer.run_fix()
    
    if success:
        print("\n✅ 修复完成！")
        print("💡 现在可以测试管理工具了")
    else:
        print("\n❌ 修复失败，请检查错误信息")

if __name__ == "__main__":
    main() 