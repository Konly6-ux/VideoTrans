#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 完整部署包生成器
生成包含exe、安装程序、文档的完整部署包
"""

import os
import sys
import shutil
import zipfile
import subprocess
from pathlib import Path
from datetime import datetime

class DeploymentPackageGenerator:
    """部署包生成器"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.dist_dir = self.project_root / "dist"
        self.installer_dir = self.project_root / "installer"
        self.deployment_dir = self.project_root / "Mimi定制版1.0_完整部署包"
        self.version = "1.0"
        self.app_name = "Mimi定制版"
        
    def log(self, message: str):
        """输出日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
        
    def check_prerequisites(self) -> bool:
        """检查前置条件"""
        self.log("[SEARCH] 检查前置条件...")
        
        # 检查exe文件
        exe_file = self.dist_dir / "sp.exe"
        if not exe_file.exists():
            self.log("[ERROR] 未找到主程序文件: dist/sp.exe")
            self.log("[TIP] 请先运行PyInstaller打包程序")
            return False
            
        # 检查图标文件
        icon_file = self.project_root / "videotrans" / "styles" / "icon.ico"
        if not icon_file.exists():
            self.log("[ERROR] 未找到图标文件: videotrans/styles/icon.ico")
            return False
            
        # 检查logo文件
        logo_file = self.project_root / "videotrans" / "styles" / "logo.png"
        if not logo_file.exists():
            self.log("[ERROR] 未找到Logo文件: videotrans/styles/logo.png")
            return False
            
        # 检查许可证文件
        license_file = self.project_root / "LICENSE.txt"
        if not license_file.exists():
            self.log("[ERROR] 未找到许可证文件: LICENSE.txt")
            return False
            
        self.log("[OK] 所有前置条件已满足")
        return True
        
    def create_deployment_structure(self):
        """创建部署包目录结构"""
        self.log("📁 创建部署包目录结构...")
        
        # 清理旧目录
        if self.deployment_dir.exists():
            shutil.rmtree(self.deployment_dir)
            
        # 创建主目录
        self.deployment_dir.mkdir(exist_ok=True)
        
        # 创建子目录
        (self.deployment_dir / "core").mkdir(exist_ok=True)
        (self.deployment_dir / "docs").mkdir(exist_ok=True)
        (self.deployment_dir / "scripts").mkdir(exist_ok=True)
        (self.deployment_dir / "tools").mkdir(exist_ok=True)
        
        self.log("[OK] 目录结构创建完成")
        
    def copy_core_files(self):
        """复制核心文件"""
        self.log("[PACKAGE] 复制核心文件...")
        
        # 复制exe文件
        exe_source = self.dist_dir / "sp.exe"
        exe_dest = self.deployment_dir / "core" / "sp.exe"
        shutil.copy2(exe_source, exe_dest)
        self.log(f"  [OK] 复制主程序: {exe_dest}")
        
        # 复制videotrans目录
        videotrans_source = self.project_root / "videotrans"
        videotrans_dest = self.deployment_dir / "core" / "videotrans"
        if videotrans_source.exists():
            shutil.copytree(videotrans_source, videotrans_dest, dirs_exist_ok=True)
            self.log(f"  [OK] 复制videotrans模块: {videotrans_dest}")
            
        # 复制其他Python文件
        for py_file in self.project_root.glob("*.py"):
            if py_file.name != "sp.py":  # 排除主程序文件
                shutil.copy2(py_file, self.deployment_dir / "core" / py_file.name)
                self.log(f"  [OK] 复制Python文件: {py_file.name}")
                
        # 复制配置文件
        for config_file in self.project_root.glob("*.json"):
            shutil.copy2(config_file, self.deployment_dir / "core" / config_file.name)
            self.log(f"  [OK] 复制配置文件: {config_file.name}")
            
        # 复制requirements文件
        req_file = self.project_root / "requirements.txt"
        if req_file.exists():
            shutil.copy2(req_file, self.deployment_dir / "core" / "requirements.txt")
            self.log("  [OK] 复制依赖文件: requirements.txt")
            
        self.log("[OK] 核心文件复制完成")
        
    def copy_documentation(self):
        """复制文档"""
        self.log("📚 复制文档...")
        
        docs_source = self.project_root / "docs"
        if docs_source.exists():
            shutil.copytree(docs_source, self.deployment_dir / "docs", dirs_exist_ok=True)
            self.log("  [OK] 复制文档目录")
            
        # 复制许可证
        license_source = self.project_root / "LICENSE.txt"
        if license_source.exists():
            shutil.copy2(license_source, self.deployment_dir / "LICENSE.txt")
            self.log("  [OK] 复制许可证文件")
            
        # 复制README
        readme_source = self.project_root / "README.md"
        if readme_source.exists():
            shutil.copy2(readme_source, self.deployment_dir / "README.md")
            self.log("  [OK] 复制README文件")
            
        self.log("[OK] 文档复制完成")
        
    def copy_scripts(self):
        """复制脚本文件"""
        self.log("[CONFIG] 复制脚本文件...")
        
        # 复制批处理脚本
        for bat_file in self.project_root.glob("*.bat"):
            shutil.copy2(bat_file, self.deployment_dir / "scripts" / bat_file.name)
            self.log(f"  [OK] 复制批处理脚本: {bat_file.name}")
            
        # 复制shell脚本
        for sh_file in self.project_root.glob("*.sh"):
            shutil.copy2(sh_file, self.deployment_dir / "scripts" / sh_file.name)
            self.log(f"  [OK] 复制Shell脚本: {sh_file.name}")
            
        # 复制工具脚本
        tool_scripts = [
            "auto_dependency_handler.py",
            "diagnostic_tool.py",
            "enhanced_error_system.py"
        ]
        
        for script in tool_scripts:
            script_path = self.project_root / script
            if script_path.exists():
                shutil.copy2(script_path, self.deployment_dir / "tools" / script)
                self.log(f"  [OK] 复制工具脚本: {script}")
                
        self.log("[OK] 脚本文件复制完成")
        
    def create_installer(self):
        """创建安装程序"""
        self.log("🔨 创建安装程序...")
        
        # 检查Inno Setup编译器
        try:
            result = subprocess.run(["iscc", "--version"], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self.log("  [OK] Inno Setup编译器已找到")
            else:
                self.log("  [WARN] Inno Setup编译器可能未正确安装")
                return False
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.log("  [ERROR] 未找到Inno Setup编译器")
            self.log("  [TIP] 请安装Inno Setup: https://jrsoftware.org/isdl.php")
            return False
            
        # 编译安装程序
        installer_script = self.project_root / "installer_script.iss"
        if not installer_script.exists():
            self.log("  [ERROR] 未找到安装程序脚本: installer_script.iss")
            return False
            
        try:
            self.log("  🔨 开始编译安装程序...")
            result = subprocess.run(["iscc", str(installer_script)], 
                                  capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                self.log("  [OK] 安装程序编译成功")
                
                # 复制安装程序到部署包
                installer_file = self.installer_dir / f"{self.app_name}{self.version}安装程序.exe"
                if installer_file.exists():
                    shutil.copy2(installer_file, self.deployment_dir / installer_file.name)
                    self.log(f"  [OK] 复制安装程序: {installer_file.name}")
                    return True
                else:
                    self.log("  [ERROR] 安装程序文件未找到")
                    return False
            else:
                self.log(f"  [ERROR] 安装程序编译失败: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.log("  [ERROR] 安装程序编译超时")
            return False
        except Exception as e:
            self.log(f"  [ERROR] 安装程序编译异常: {e}")
            return False
            
    def create_version_info(self):
        """创建版本信息文件"""
        self.log("[NOTE] 创建版本信息...")
        
        version_info = {
            "app_name": self.app_name,
            "version": self.version,
            "build_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "python_version": sys.version,
            "platform": sys.platform,
            "features": [
                "视频翻译配音",
                "多语言支持",
                "语音识别",
                "文本转语音",
                "字幕处理",
                "批量处理",
                "Windows优化"
            ]
        }
        
        # 创建版本文件
        version_file = self.deployment_dir / "version.json"
        import json
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(version_info, f, ensure_ascii=False, indent=2)
            
        self.log("[OK] 版本信息创建完成")
        
    def create_quick_start_guide(self):
        """创建快速开始指南"""
        self.log("📖 创建快速开始指南...")
        
        guide_content = f"""# {self.app_name} {self.version} 快速开始指南

## [START] 快速开始

### 方法一：使用安装程序（推荐）
1. 运行 `{self.app_name}{self.version}安装程序.exe`
2. 按照安装向导完成安装
3. 从开始菜单或桌面快捷方式启动程序

### 方法二：直接运行
1. 解压部署包到任意目录
2. 运行 `core/sp.exe`
3. 开始使用

## 📋 系统要求
- Windows 7 或更高版本（64位）
- 至少 4GB 内存
- 至少 2GB 可用磁盘空间
- 推荐：NVIDIA GPU（支持CUDA）

## [AIM] 主要功能
- 视频语音识别
- 多语言翻译
- 智能配音
- 字幕处理
- 批量处理
- 音色克隆

## [CONFIG] 首次使用
1. 启动程序
2. 选择视频文件
3. 配置识别和翻译参数
4. 开始处理

## 📞 技术支持
- GitHub: https://github.com/mimi-custom
- 邮箱: support@mimi-custom.com
- QQ群: 123456789

## 📄 许可证
本软件遵循MIT许可证，详见LICENSE.txt文件。

---
版本: {self.version}
构建日期: {datetime.now().strftime("%Y-%m-%d")}
"""
        
        guide_file = self.deployment_dir / "快速开始指南.md"
        with open(guide_file, 'w', encoding='utf-8') as f:
            f.write(guide_content)
            
        self.log("[OK] 快速开始指南创建完成")
        
    def create_zip_package(self):
        """创建ZIP压缩包"""
        self.log("[PACKAGE] 创建ZIP压缩包...")
        
        zip_filename = f"{self.app_name}{self.version}_完整部署包.zip"
        zip_path = self.project_root / zip_filename
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(self.deployment_dir):
                for file in files:
                    file_path = Path(root) / file
                    arc_name = file_path.relative_to(self.deployment_dir)
                    zipf.write(file_path, arc_name)
                    self.log(f"  [NOTE] 添加文件: {arc_name}")
                    
        self.log(f"[OK] ZIP压缩包创建完成: {zip_filename}")
        return zip_path
        
    def generate(self):
        """生成完整部署包"""
        self.log("[SUCCESS] 开始生成Mimi定制版1.0完整部署包")
        self.log("=" * 50)
        
        # 检查前置条件
        if not self.check_prerequisites():
            return False
            
        # 创建目录结构
        self.create_deployment_structure()
        
        # 复制文件
        self.copy_core_files()
        self.copy_documentation()
        self.copy_scripts()
        
        # 创建安装程序
        if not self.create_installer():
            self.log("[WARN] 安装程序创建失败，继续生成其他文件")
            
        # 创建额外文件
        self.create_version_info()
        self.create_quick_start_guide()
        
        # 创建ZIP包
        zip_path = self.create_zip_package()
        
        # 输出总结
        self.log("=" * 50)
        self.log("[SUCCESS] 部署包生成完成！")
        self.log(f"📁 部署包目录: {self.deployment_dir}")
        self.log(f"[PACKAGE] ZIP压缩包: {zip_path}")
        self.log(f"[STATS] 部署包大小: {self.get_dir_size(self.deployment_dir):,} 字节")
        self.log(f"[STATS] ZIP包大小: {zip_path.stat().st_size:,} 字节")
        
        return True
        
    def get_dir_size(self, path: Path) -> int:
        """获取目录大小"""
        total_size = 0
        for root, dirs, files in os.walk(path):
            for file in files:
                file_path = Path(root) / file
                total_size += file_path.stat().st_size
        return total_size

def main():
    """主函数"""
    generator = DeploymentPackageGenerator()
    success = generator.generate()
    
    if success:
        print("\n[SUCCESS] 部署包生成成功！")
        print("您现在可以分发这个完整的部署包了。")
    else:
        print("\n[ERROR] 部署包生成失败！")
        print("请检查错误信息并修复问题。")
        
    input("\n按回车键退出...")

if __name__ == "__main__":
    main() 