#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
综合修复脚本 - 解决所有已知问题
包括mimi_custom模块导入、路径修复、依赖检查等
"""

import os
import sys
import shutil
import importlib
from pathlib import Path
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ComprehensiveFixer:
    """综合修复器"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.videotrans_dir = self.project_root / "videotrans"
        self.mimi_custom_dir = self.project_root / "mimi_custom"
        
    def create_mimi_custom_alias(self):
        """创建mimi_custom模块别名，重定向到videotrans"""
        logger.info("[CONFIG] 创建mimi_custom模块别名...")
        
        # 创建mimi_custom目录（如果不存在）
        if not self.mimi_custom_dir.exists():
            self.mimi_custom_dir.mkdir(exist_ok=True)
            logger.info("[OK] 创建mimi_custom目录")
        
        # 创建__init__.py文件
        init_file = self.mimi_custom_dir / "__init__.py"
        if not init_file.exists():
            init_file.write_text("""
# mimi_custom模块别名
# 重定向到videotrans模块

import sys
from pathlib import Path

# 添加videotrans路径
project_root = Path(__file__).parent.parent
videotrans_path = project_root / "videotrans"
if str(videotrans_path) not in sys.path:
    sys.path.insert(0, str(videotrans_path))

# 导入videotrans模块
try:
    import videotrans
    # 将videotrans的所有内容复制到mimi_custom命名空间
    globals().update(videotrans.__dict__)
except ImportError as e:
    print(f"[WARN] 无法导入videotrans模块: {e}")
""", encoding='utf-8')
            logger.info("[OK] 创建mimi_custom/__init__.py")
        
        # 创建task目录和trans_create.py
        task_dir = self.mimi_custom_dir / "task"
        task_dir.mkdir(exist_ok=True)
        
        task_init = task_dir / "__init__.py"
        if not task_init.exists():
            task_init.write_text("""
# mimi_custom.task模块别名
from videotrans.task import *
""", encoding='utf-8')
        
        trans_create_file = task_dir / "trans_create.py"
        if not trans_create_file.exists():
            trans_create_file.write_text("""
# mimi_custom.task.trans_create模块别名
from videotrans.task.trans_create import *
""", encoding='utf-8')
            logger.info("[OK] 创建mimi_custom/task/trans_create.py")
        
        # 创建util目录和tools.py
        util_dir = self.mimi_custom_dir / "util"
        util_dir.mkdir(exist_ok=True)
        
        util_init = util_dir / "__init__.py"
        if not util_init.exists():
            util_init.write_text("""
# mimi_custom.util模块别名
from videotrans.util import *
""", encoding='utf-8')
        
        tools_file = util_dir / "tools.py"
        if not tools_file.exists():
            tools_file.write_text("""
# mimi_custom.util.tools模块别名
from videotrans.util.tools import *
""", encoding='utf-8')
            logger.info("[OK] 创建mimi_custom/util/tools.py")
        
        # 创建language目录和en.json
        language_dir = self.mimi_custom_dir / "language"
        language_dir.mkdir(exist_ok=True)
        
        # 复制videotrans/language中的文件到mimi_custom/language
        source_language_dir = self.videotrans_dir / "language"
        if source_language_dir.exists():
            for file_path in source_language_dir.glob("*.json"):
                target_file = language_dir / file_path.name
                if not target_file.exists():
                    shutil.copy2(file_path, target_file)
                    logger.info(f"[OK] 复制语言文件: {file_path.name}")
        
        logger.info("[OK] mimi_custom模块别名创建完成")
    
    def fix_import_paths(self):
        """修复导入路径"""
        logger.info("[CONFIG] 修复导入路径...")
        
        # 修复sp.py中的导入
        sp_file = self.project_root / "sp.py"
        if sp_file.exists():
            content = sp_file.read_text(encoding='utf-8')
            
            # 替换导入路径
            replacements = [
                ("from mimi_custom", "from videotrans"),
                ("import mimi_custom", "import videotrans"),
                ("mimi_custom.", "videotrans."),
            ]
            
            for old, new in replacements:
                content = content.replace(old, new)
            
            sp_file.write_text(content, encoding='utf-8')
            logger.info("[OK] 修复sp.py中的导入路径")
    
    def fix_config_files(self):
        """修复配置文件中的路径"""
        logger.info("[CONFIG] 修复配置文件...")
        
        # 修复params.json.example
        params_file = self.project_root / "params.json.example"
        if params_file.exists():
            content = params_file.read_text(encoding='utf-8')
            content = content.replace("mimi_custom", "videotrans")
            params_file.write_text(content, encoding='utf-8')
            logger.info("[OK] 修复params.json.example")
        
        # 检查并修复videotrans目录中的配置文件
        config_files = [
            "videotrans/configure/_base.py",
            "videotrans/configure/__init__.py"
        ]
        
        for config_file in config_files:
            file_path = self.project_root / config_file
            if file_path.exists():
                content = file_path.read_text(encoding='utf-8')
                if "mimi_custom" in content:
                    content = content.replace("mimi_custom", "videotrans")
                    file_path.write_text(content, encoding='utf-8')
                    logger.info(f"[OK] 修复配置文件: {config_file}")
    
    def check_and_fix_dependencies(self):
        """检查并修复依赖"""
        logger.info("[CONFIG] 检查依赖...")
        
        # 检查必要的目录和文件
        required_dirs = [
            "videotrans",
            "models", 
            "ffmpeg",
            "docs"
        ]
        
        for dir_name in required_dirs:
            dir_path = self.project_root / dir_name
            if not dir_path.exists():
                logger.warning(f"[WARN] 缺少目录: {dir_name}")
            else:
                logger.info(f"[OK] 目录存在: {dir_name}")
        
        # 检查Python路径
        if str(self.project_root) not in sys.path:
            sys.path.insert(0, str(self.project_root))
            logger.info("[OK] 添加项目根目录到Python路径")
        
        if str(self.videotrans_dir) not in sys.path:
            sys.path.insert(0, str(self.videotrans_dir))
            logger.info("[OK] 添加videotrans目录到Python路径")
    
    def fix_sp_py_imports(self):
        """修复sp.py中的导入问题"""
        logger.info("[CONFIG] 修复sp.py导入问题...")
        
        sp_file = self.project_root / "sp.py"
        if sp_file.exists():
            content = sp_file.read_text(encoding='utf-8')
            
            # 添加路径设置到sp.py开头
            path_setup = '''
# 添加项目路径到sys.path
import sys
import os
from pathlib import Path

# 获取当前文件所在目录
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

# 设置环境变量
os.environ['PYTHONPATH'] = str(current_dir) + os.pathsep + str(current_dir / "videotrans")
'''
            
            # 检查是否已经添加了路径设置
            if "sys.path.insert(0, str(current_dir))" not in content:
                # 在文件开头添加路径设置
                lines = content.split('\n')
                # 找到第一个import语句的位置
                import_index = 0
                for i, line in enumerate(lines):
                    if line.strip().startswith('import ') or line.strip().startswith('from '):
                        import_index = i
                        break
                
                # 在import语句之前插入路径设置
                lines.insert(import_index, path_setup)
                content = '\n'.join(lines)
                
                sp_file.write_text(content, encoding='utf-8')
                logger.info("[OK] 在sp.py中添加了路径设置")
            
            # 修复其他导入问题
            replacements = [
                ("from mimi_custom", "from videotrans"),
                ("import mimi_custom", "import videotrans"),
                ("mimi_custom.", "videotrans."),
            ]
            
            for old, new in replacements:
                content = content.replace(old, new)
            
            sp_file.write_text(content, encoding='utf-8')
            logger.info("[OK] 修复sp.py中的导入路径")
    
    def run_all_fixes(self):
        """运行所有修复"""
        logger.info("[START] 开始综合修复...")
        
        try:
            self.create_mimi_custom_alias()
            self.fix_import_paths()
            self.fix_config_files()
            self.check_and_fix_dependencies()
            self.fix_sp_py_imports()
            
            logger.info("[SUCCESS] 综合修复完成！")
            logger.info("[NOTE] 修复内容:")
            logger.info("   [OK] 创建mimi_custom模块别名")
            logger.info("   [OK] 修复导入路径")
            logger.info("   [OK] 修复配置文件")
            logger.info("   [OK] 检查依赖")
            logger.info("   [OK] 修复sp.py导入问题")
            
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] 修复过程中出现错误: {e}")
            return False

def main():
    """主函数"""
    print("[CONFIG] Mimi定制版综合修复工具")
    print("=" * 50)
    
    fixer = ComprehensiveFixer()
    success = fixer.run_all_fixes()
    
    if success:
        print("\n[SUCCESS] 修复完成！现在可以尝试运行程序了")
        print("[TIP] 使用以下方式启动:")
        print("   python sp.py")
    else:
        print("\n[ERROR] 修复失败，请检查错误信息")
    
    input("\n按回车键退出...")

if __name__ == "__main__":
    main() 