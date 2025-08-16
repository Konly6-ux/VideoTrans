#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重新构建管理工具
专门用于重新构建修复后的管理工具EXE文件
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

class AdminToolRebuilder:
    def __init__(self):
        self.project_root = Path.cwd()
        self.temp_dir = self.project_root / "temp_admin_build"
        self.dist_dir = self.project_root / "dist" / "Mimi定制版2.0_安装包"
        self.admin_tools_gui_path = self.project_root / "admin_tools_gui.py"
        
    def clean_temp_dir(self):
        """清理临时目录"""
        print("🧹 清理临时构建目录...")
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
        self.temp_dir.mkdir(exist_ok=True)
        print("✅ 临时目录清理完成")
        
    def copy_admin_tools_gui(self):
        """复制修复后的管理工具文件"""
        print("📁 复制修复后的管理工具文件...")
        
        if not self.admin_tools_gui_path.exists():
            print("❌ admin_tools_gui.py 文件不存在")
            return False
            
        # 复制到临时目录
        shutil.copy2(self.admin_tools_gui_path, self.temp_dir / "admin_tools_gui.py")
        print("✅ 管理工具文件复制完成")
        return True
        
    def create_admin_spec(self):
        """创建管理工具的PyInstaller spec文件"""
        print("📝 创建管理工具spec文件...")
        
        spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['admin_tools_gui.py'],
    pathex=[r'{self.temp_dir}'],
    binaries=[],
    datas=[
        (r'{self.project_root}/deployment', 'deployment'),
        (r'{self.project_root}/icon.ico', '.'),
        (r'{self.project_root}/logo_*.png', '.'),
        (r'{self.project_root}/splash_screen.png', '.'),
        (r'{self.project_root}/version.json', '.'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtGui', 
        'PySide6.QtWidgets',
        'PySide6.QtNetwork',
        'PySide6.QtPrintSupport',
        'PySide6.QtSvg',
        'PySide6.QtSvgWidgets',
        'PySide6.QtOpenGL',
        'PySide6.QtOpenGLWidgets',
        'PySide6.sip',
        'requests',
        'urllib3',
        'certifi',
        'charset_normalizer',
        'idna',
        'sqlite3',
        'json',
        'datetime',
        'pathlib',
        'subprocess',
        'threading',
        'time',
        'traceback',
        'sys',
        'os',
        'flask',
        'flask_cors',
        'flask_sqlalchemy',
        'werkzeug',
        'jinja2',
        'markupsafe',
        'itsdangerous',
        'click',
        'blinker',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Mimi管理工具2.0',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=r'{self.project_root}/icon.ico',
)
'''
        
        spec_path = self.temp_dir / "admin_tools_gui.spec"
        with open(spec_path, 'w', encoding='utf-8') as f:
            f.write(spec_content)
            
        print("✅ spec文件创建完成")
        return spec_path
        
    def build_admin_exe(self, spec_path):
        """构建管理工具EXE"""
        print("🔨 开始构建管理工具EXE...")
        
        try:
            # 切换到临时目录
            os.chdir(self.temp_dir)
            
            # 运行PyInstaller
            cmd = ['pyinstaller', '--clean', str(spec_path)]
            print(f"执行命令: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                encoding='utf-8', 
                errors='ignore'
            )
            
            if result.returncode == 0:
                print("✅ 管理工具EXE构建成功")
                return True
            else:
                print(f"❌ 构建失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ 构建异常: {e}")
            return False
        finally:
            # 切换回原目录
            os.chdir(self.project_root)
            
    def copy_new_exe_to_dist(self):
        """将新构建的EXE复制到dist目录"""
        print("📁 复制新EXE到dist目录...")
        
        # 新构建的EXE路径
        new_exe_path = self.temp_dir / "dist" / "Mimi管理工具2.0.exe"
        
        if not new_exe_path.exists():
            print("❌ 新构建的EXE文件不存在")
            return False
            
        # 复制到dist目录
        dist_exe_path = self.dist_dir / "Mimi管理工具2.0.exe"
        
        # 备份旧文件
        if dist_exe_path.exists():
            backup_path = self.dist_dir / "Mimi管理工具2.0.exe.backup"
            shutil.copy2(dist_exe_path, backup_path)
            print("✅ 旧EXE文件已备份")
            
        # 复制新文件
        shutil.copy2(new_exe_path, dist_exe_path)
        print("✅ 新EXE文件复制完成")
        
        # 复制到admin_tools目录
        admin_tools_exe_path = self.dist_dir / "admin_tools" / "Mimi管理工具2.0.exe"
        if admin_tools_exe_path.parent.exists():
            shutil.copy2(new_exe_path, admin_tools_exe_path)
            print("✅ admin_tools目录EXE更新完成")
            
        return True
        
    def verify_build(self):
        """验证构建结果"""
        print("🔍 验证构建结果...")
        
        dist_exe_path = self.dist_dir / "Mimi管理工具2.0.exe"
        
        if not dist_exe_path.exists():
            print("❌ 新EXE文件不存在")
            return False
            
        # 检查文件大小
        file_size = dist_exe_path.stat().st_size / (1024 * 1024)  # MB
        print(f"✅ EXE文件大小: {file_size:.1f} MB")
        
        if file_size < 10:  # 如果小于10MB，可能构建有问题
            print("⚠️ EXE文件过小，可能构建不完整")
            return False
        elif file_size < 50:  # 如果小于50MB，给出警告但继续
            print("⚠️ EXE文件较小，但可能正常")
            
        print("✅ 构建验证通过")
        return True
        
    def run_rebuild(self):
        """运行完整重新构建流程"""
        print("Mimi定制版 2.0 管理工具重新构建脚本")
        print("=" * 60)
        print("此脚本将重新构建修复后的管理工具EXE文件")
        print("=" * 60)
        
        try:
            # 1. 清理临时目录
            self.clean_temp_dir()
            
            # 2. 复制修复后的文件
            if not self.copy_admin_tools_gui():
                return False
                
            # 3. 创建spec文件
            spec_path = self.create_admin_spec()
            
            # 4. 构建EXE
            if not self.build_admin_exe(spec_path):
                return False
                
            # 5. 复制到dist目录
            if not self.copy_new_exe_to_dist():
                return False
                
            # 6. 验证构建
            if not self.verify_build():
                return False
                
            print("\n🎉 管理工具重新构建成功！")
            print("📦 新EXE文件已更新到dist目录")
            return True
            
        except Exception as e:
            print(f"\n❌ 重新构建失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            # 清理临时目录
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                print("🧹 临时目录已清理")

def main():
    """主函数"""
    rebuilder = AdminToolRebuilder()
    success = rebuilder.run_rebuild()
    
    if success:
        print("\n✅ 重新构建完成！")
        print("💡 现在可以测试新的管理工具EXE了")
        print("📁 文件位置: dist/Mimi定制版2.0_安装包/Mimi管理工具2.0.exe")
    else:
        print("\n❌ 重新构建失败，请检查错误信息")

if __name__ == "__main__":
    main() 