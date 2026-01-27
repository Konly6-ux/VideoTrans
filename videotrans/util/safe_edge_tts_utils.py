#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安全的 Edge TTS 工具函数
提供防御性的版本获取和模块检查
"""

import sys
import os
import subprocess


def get_edge_tts_version(edge_tts_module=None):
    """
    安全获取 edge-tts 版本号
    
    尝试多种方法：
    1. edge_tts.__version__
    2. importlib.metadata.version('edge-tts')
    3. pip show edge-tts
    
    Args:
        edge_tts_module: edge_tts 模块对象（可选）
    
    Returns:
        str: 版本号，如果无法获取则返回 "Unknown"
    """
    # 方法1：从模块属性获取
    if edge_tts_module is not None:
        try:
            return edge_tts_module.__version__
        except AttributeError:
            pass
    
    # 方法2：尝试导入并获取
    if edge_tts_module is None:
        try:
            import edge_tts
            return edge_tts.__version__
        except (ImportError, AttributeError):
            pass
    
    # 方法3：使用 importlib.metadata
    try:
        from importlib.metadata import version
        return version('edge-tts')
    except Exception:
        pass
    
    # 方法4：使用 pip show
    try:
        import shutil
        python_exe = shutil.which("python")
        if not python_exe:
            python_exe = sys.executable
        
        result = subprocess.run(
            [python_exe, '-m', 'pip', 'show', 'edge-tts'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        if result.returncode == 0:
            for line in result.stdout.split('\n'):
                if line.startswith('Version:'):
                    return line.split(':')[1].strip()
    except Exception:
        pass
    
    # 所有方法都失败了
    return "Unknown"


def check_edge_tts_available():
    """
    检查 edge-tts 是否可用
    
    Returns:
        tuple: (bool, str) - (是否可用, 消息)
    """
    try:
        import edge_tts
        version = get_edge_tts_version(edge_tts)
        return True, f"edge-tts {version} 可用"
    except ImportError as e:
        return False, f"edge-tts 未安装: {e}"
    except Exception as e:
        return False, f"edge-tts 检查失败: {e}"


def get_edge_tts_module_info():
    """
    获取 edge-tts 模块的详细信息
    
    Returns:
        dict: 包含版本、路径等信息的字典
    """
    info = {
        'available': False,
        'version': 'Unknown',
        'path': 'Unknown',
        'error': None
    }
    
    try:
        import edge_tts
        info['available'] = True
        info['version'] = get_edge_tts_version(edge_tts)
        info['path'] = getattr(edge_tts, '__file__', 'Unknown')
    except ImportError as e:
        info['error'] = f"ImportError: {e}"
    except Exception as e:
        info['error'] = f"Exception: {e}"
    
    return info


def safe_reload_edge_tts():
    """
    安全地重载 edge-tts 模块
    
    删除所有 edge_tts.* 模块并重新导入
    
    Returns:
        tuple: (bool, str, dict) - (是否成功, 消息, 模块信息)
    """
    try:
        # 删除所有 edge_tts 相关模块
        modules_to_remove = [key for key in list(sys.modules.keys()) if key.startswith('edge_tts')]
        for module_name in modules_to_remove:
            del sys.modules[module_name]
        
        # 重新导入
        import edge_tts
        
        # 获取模块信息
        info = get_edge_tts_module_info()
        
        if info['available']:
            return True, f"重载成功，版本: {info['version']}", info
        else:
            return False, f"重载失败: {info['error']}", info
    
    except Exception as e:
        return False, f"重载异常: {e}", {'available': False, 'error': str(e)}


def find_python_executable():
    """
    在打包环境中找到真正的 python.exe
    
    Returns:
        str: python.exe 的路径，如果找不到则返回 None
    """
    import shutil
    
    # 方法1：从 PATH 中查找
    python_exe = shutil.which("python")
    if python_exe and os.path.exists(python_exe):
        return python_exe
    
    # 方法2：检查常见路径
    possible_paths = [
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python310\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python39\python.exe",
        r"C:\Python311\python.exe",
        r"C:\Python310\python.exe",
        r"C:\Python39\python.exe",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    # 方法3：如果不是打包环境，使用 sys.executable
    if not getattr(sys, 'frozen', False):
        return sys.executable
    
    return None


def get_site_packages_path():
    """
    获取正确的 site-packages 路径
    
    Returns:
        str: site-packages 路径，如果找不到则返回 None
    """
    python_exe = find_python_executable()
    if not python_exe:
        return None
    
    try:
        result = subprocess.run(
            [python_exe, '-c', 'import site; sp = site.getsitepackages(); print(sp[1] if len(sp) > 1 else sp[0])'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        if result.returncode == 0:
            site_packages = result.stdout.strip()
            if os.path.exists(site_packages):
                return site_packages
    except Exception:
        pass
    
    return None


if __name__ == "__main__":
    # 测试
    print("=" * 60)
    print("测试 safe_edge_tts_utils")
    print("=" * 60)
    print()
    
    # 测试1：检查可用性
    print("[1] 检查 edge-tts 可用性...")
    available, message = check_edge_tts_available()
    print(f"  结果: {message}")
    print()
    
    # 测试2：获取模块信息
    print("[2] 获取模块信息...")
    info = get_edge_tts_module_info()
    print(f"  可用: {info['available']}")
    print(f"  版本: {info['version']}")
    print(f"  路径: {info['path']}")
    if info['error']:
        print(f"  错误: {info['error']}")
    print()
    
    # 测试3：找到 python.exe
    print("[3] 查找 python.exe...")
    python_exe = find_python_executable()
    print(f"  路径: {python_exe}")
    print()
    
    # 测试4：获取 site-packages
    print("[4] 获取 site-packages...")
    site_packages = get_site_packages_path()
    print(f"  路径: {site_packages}")
    print()
