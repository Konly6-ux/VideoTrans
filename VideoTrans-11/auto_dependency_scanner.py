#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动依赖扫描工具
扫描项目中所有Python文件的import语句，生成完整的hiddenimports列表
确保PyInstaller打包时不遗漏任何模块
"""

import os
import re
import ast
import sys
from pathlib import Path
from typing import Set, List, Dict
import json

class DependencyScanner:
    """依赖扫描器"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.imports = set()
        self.from_imports = set()
        self.dynamic_imports = set()
        self.package_imports = set()
        
        # 标准库模块（不需要打包）
        self.stdlib_modules = {
            'os', 'sys', 'json', 'time', 'datetime', 'math', 'random', 'string',
            'pathlib', 'collections', 'itertools', 'functools', 'operator',
            'threading', 'multiprocessing', 'asyncio', 'concurrent', 'queue',
            'logging', 'warnings', 'traceback', 'inspect', 'copy', 'pickle',
            'sqlite3', 'csv', 'xml', 'html', 'urllib', 'http', 'email',
            'tempfile', 'shutil', 'glob', 'fnmatch', 'linecache', 'textwrap',
            'unicodedata', 'locale', 'codecs', 'encodings', 'io', 'struct',
            'array', 'weakref', 'types', 'contextlib', 'abc', 'numbers',
            'decimal', 'fractions', 'statistics', 'hashlib', 'hmac', 'secrets',
            'ssl', 'socket', 'socketserver', 'select', 'selectors', 'signal',
            'subprocess', 'platform', 'ctypes', 'mmap', 'winreg', 'winsound',
            'zlib', 'gzip', 'bz2', 'lzma', 'zipfile', 'tarfile',
            'configparser', 'argparse', 'getopt', 'getpass', 'readline',
            'rlcompleter', 'cmd', 'shlex', 'pprint', 'repr', 'difflib',
            'calendar', 'sched', 'uuid', 'enum', 'dataclasses', 'typing',
            'importlib', 'pkgutil', 'runpy', 'builtins'
        }
        
        # 第三方包的重要子模块
        self.important_submodules = {
            'torch': ['nn', 'optim', 'utils', 'cuda', 'jit', 'hub', 'backends'],
            'transformers': ['models', 'pipelines', 'tokenization', 'training'],
            'PySide6': ['QtCore', 'QtGui', 'QtWidgets', 'QtMultimedia', 'QtNetwork'],
            'PyQt5': ['QtCore', 'QtGui', 'QtWidgets', 'QtMultimedia', 'QtNetwork'],
            'numpy': ['linalg', 'random', 'fft', 'ma', 'polynomial'],
            'scipy': ['stats', 'optimize', 'interpolate', 'integrate', 'special'],
            'sklearn': ['metrics', 'model_selection', 'preprocessing', 'ensemble'],
            'pandas': ['io', 'plotting', 'api', 'testing'],
            'requests': ['adapters', 'auth', 'cookies', 'exceptions'],
            'aiohttp': ['web', 'client', 'multipart', 'connector'],
            'google': ['cloud', 'auth', 'api_core', 'generativeai'],
            'azure': ['cognitiveservices', 'ai', 'core'],
            'openai': ['types', 'resources'],
            'anthropic': ['types', 'resources'],
        }
    
    def scan_file(self, file_path: Path) -> None:
        """扫描单个Python文件"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 解析AST
            try:
                tree = ast.parse(content)
                self._extract_imports_from_ast(tree)
            except SyntaxError:
                # 如果AST解析失败，使用正则表达式
                self._extract_imports_from_regex(content)
                
        except Exception as e:
            print(f"警告：扫描文件失败: {file_path} - {e}")
    
    def _extract_imports_from_ast(self, tree: ast.AST) -> None:
        """从AST中提取import语句"""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.imports.add(alias.name)
                    
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    self.from_imports.add(node.module)
                    for alias in node.names:
                        if alias.name != '*':
                            full_name = f"{node.module}.{alias.name}"
                            self.from_imports.add(full_name)
    
    def _extract_imports_from_regex(self, content: str) -> None:
        """使用正则表达式提取import语句"""
        # 匹配 import xxx
        import_pattern = r'^import\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*)'
        for match in re.finditer(import_pattern, content, re.MULTILINE):
            self.imports.add(match.group(1))
        
        # 匹配 from xxx import yyy
        from_pattern = r'^from\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*)\s+import'
        for match in re.finditer(from_pattern, content, re.MULTILINE):
            self.from_imports.add(match.group(1))
    
    def scan_project(self) -> None:
        """扫描整个项目"""
        print(f"正在扫描项目: {self.project_root}")
        
        for py_file in self.project_root.rglob('*.py'):
            # 跳过一些不必要的目录
            if any(skip in str(py_file) for skip in [
                '__pycache__', '.git', 'dist', 'build', 'venv', 'env',
                '.pytest_cache', '.mypy_cache', 'node_modules'
            ]):
                continue
                
            print(f"  扫描文件: {py_file.relative_to(self.project_root)}")
            self.scan_file(py_file)
    
    def _get_package_name(self, module_name: str) -> str:
        """获取包名（顶级模块名）"""
        return module_name.split('.')[0]
    
    def _is_local_module(self, module_name: str) -> bool:
        """判断是否为本地模块"""
        package_name = self._get_package_name(module_name)
        
        # 检查是否为项目内的模块
        local_packages = {'videotrans', 'mimi_custom'}
        if package_name in local_packages:
            return True
            
        # 检查是否为相对导入
        if module_name.startswith('.'):
            return True
            
        return False
    
    def _expand_important_submodules(self, package_name: str) -> List[str]:
        """展开重要的子模块"""
        modules = [package_name]
        
        if package_name in self.important_submodules:
            for submodule in self.important_submodules[package_name]:
                modules.append(f"{package_name}.{submodule}")
        
        return modules
    
    def generate_hiddenimports(self) -> List[str]:
        """生成hiddenimports列表"""
        all_imports = self.imports.union(self.from_imports)
        hiddenimports = set()
        
        for module_name in all_imports:
            package_name = self._get_package_name(module_name)
            
            # 跳过标准库
            if package_name in self.stdlib_modules:
                continue
            
            # 跳过本地模块（会被自动包含）
            if self._is_local_module(module_name):
                continue
            
            # 添加模块和重要子模块
            expanded_modules = self._expand_important_submodules(package_name)
            hiddenimports.update(expanded_modules)
            
            # 添加原始模块名
            hiddenimports.add(module_name)
        
        # 添加一些常见的隐藏导入
        common_hiddenimports = [
            'pkg_resources',
            'packaging.requirements',
            'packaging.version',
            'packaging.specifiers',
            'distutils',
            'setuptools',
            'wheel',
            'certifi',
            'urllib3.packages.six',
            'urllib3.util.retry',
            'charset_normalizer',
            'idna',
            'requests.packages.urllib3',
            'requests.adapters',
            'requests.auth',
            'requests.cookies',
            'requests.models',
            'requests.sessions',
            'requests.exceptions',
            'json',
            'yaml',
            'toml',
            '_ssl',
            '_socket',
            '_ctypes',
            'ctypes.wintypes',
            'win32api',
            'win32con',
            'win32file',
            'win32process',
            'pywintypes',
            'msvcrt',
            'winsound',
        ]
        
        hiddenimports.update(common_hiddenimports)
        
        return sorted(list(hiddenimports))
    
    def generate_report(self) -> Dict:
        """生成详细报告"""
        hiddenimports = self.generate_hiddenimports()
        
        report = {
            "scan_summary": {
                "total_imports": len(self.imports),
                "total_from_imports": len(self.from_imports),
                "total_hiddenimports": len(hiddenimports)
            },
            "imports": sorted(list(self.imports)),
            "from_imports": sorted(list(self.from_imports)),
            "hiddenimports": hiddenimports,
            "package_analysis": {}
        }
        
        # 分析包使用情况
        all_imports = self.imports.union(self.from_imports)
        package_count = {}
        
        for module_name in all_imports:
            package_name = self._get_package_name(module_name)
            if package_name not in self.stdlib_modules and not self._is_local_module(module_name):
                package_count[package_name] = package_count.get(package_name, 0) + 1
        
        report["package_analysis"] = dict(sorted(package_count.items(), key=lambda x: x[1], reverse=True))
        
        return report
    
    def save_report(self, output_file: str = "dependency_report.json") -> None:
        """保存报告到文件"""
        report = self.generate_report()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"依赖报告已保存到: {output_file}")
        print(f"   - 总导入数: {report['scan_summary']['total_imports']}")
        print(f"   - From导入数: {report['scan_summary']['total_from_imports']}")
        print(f"   - 隐藏导入数: {report['scan_summary']['total_hiddenimports']}")
        
        # 显示主要包
        print("主要第三方包:")
        for package, count in list(report["package_analysis"].items())[:10]:
            print(f"   - {package}: {count} 次使用")

def main():
    """主函数"""
    scanner = DependencyScanner()
    scanner.scan_project()
    scanner.save_report()
    
    # 生成hiddenimports.py文件
    hiddenimports = scanner.generate_hiddenimports()
    
    with open("hiddenimports.py", "w", encoding="utf-8") as f:
        f.write("# 自动生成的隐藏导入列表\n")
        f.write("# 生成时间: " + str(Path(__file__).stat().st_mtime) + "\n\n")
        f.write("HIDDENIMPORTS = [\n")
        for module in hiddenimports:
            f.write(f"    '{module}',\n")
        f.write("]\n")
    
    print(f"隐藏导入列表已保存到: hiddenimports.py")
    print(f"   包含 {len(hiddenimports)} 个模块")

if __name__ == "__main__":
    main() 