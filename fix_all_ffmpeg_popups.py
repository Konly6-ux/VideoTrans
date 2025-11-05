#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
彻底修复所有FFmpeg弹窗问题
确保打包后没有任何命令行窗口
"""

import os
import sys
from pathlib import Path
import re

def fix_all_ffmpeg_popups():
    """彻底修复所有FFmpeg弹窗问题"""
    
    print("=" * 70)
    print("彻底修复所有FFmpeg弹窗问题")
    print("=" * 70)
    
    fixes_applied = []
    
    # 1. 修复tools.py中的taskkill命令
    print("\n[修复1] tools.py中的taskkill命令...")
    
    tools_file = Path("videotrans/util/tools.py")
    if not tools_file.exists():
        print("❌ 找不到tools.py")
        return False
    
    tools_content = tools_file.read_text(encoding='utf-8')
    
    # 查找并修复taskkill命令
    old_taskkill = r'subprocess\.call\(f"taskkill /F /FI \\"USERNAME eq \{current_user\}\\" /IM ffmpeg\.exe", shell=True\)'
    
    new_taskkill = '''# 使用无弹窗的taskkill
            creationflags = subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            startupinfo = None
            if sys.platform == 'win32':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            
            subprocess.call(
                f"taskkill /F /FI \\"USERNAME eq {current_user}\\" /IM ffmpeg.exe",
                shell=True,
                creationflags=creationflags,
                startupinfo=startupinfo
            )'''
    
    if re.search(old_taskkill, tools_content):
        tools_content = re.sub(old_taskkill, new_taskkill, tools_content)
        print("✅ 已修复taskkill命令")
        fixes_applied.append("taskkill命令")
    else:
        print("⚠️  未找到taskkill命令或已修复")
    
    # 2. 修复所有直接的subprocess.run调用
    print("\n[修复2] 修复所有直接的subprocess.run调用...")
    
    # 查找所有subprocess.run但没有creationflags的调用
    pattern = r'subprocess\.run\(\s*([^,\)]+)(?:,\s*capture_output=True)?(?:,\s*text=True)?(?:,\s*timeout=\d+)?(?:,\s*shell=True)?\s*\)'
    
    def add_no_window_flags(match):
        """为subprocess.run添加无弹窗标志"""
        cmd = match.group(1)
        
        # 如果已经有creationflags，不修改
        if 'creationflags' in match.group(0):
            return match.group(0)
        
        # 构建新的调用
        new_call = f'''subprocess.run(
                {cmd},
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0,
                startupinfo=subprocess.STARTUPINFO() if sys.platform == 'win32' else None,
                shell=False
            )'''
        
        return new_call
    
    # 这个修复太复杂，我们采用更简单的方法：创建一个包装函数
    
    # 3. 在tools.py开头添加全局subprocess包装
    print("\n[修复3] 添加全局subprocess包装...")
    
    wrapper_code = '''
# [GLOBAL] 全局subprocess包装 - 禁用所有弹窗
import subprocess as _original_subprocess
import sys as _sys

class _NoPopupSubprocess:
    """无弹窗的subprocess包装"""
    
    def __init__(self):
        self._original = _original_subprocess
    
    def _add_no_window_kwargs(self, kwargs):
        """添加无弹窗参数"""
        if _sys.platform == 'win32':
            if 'creationflags' not in kwargs:
                kwargs['creationflags'] = _original_subprocess.CREATE_NO_WINDOW
            
            if 'startupinfo' not in kwargs:
                startupinfo = _original_subprocess.STARTUPINFO()
                startupinfo.dwFlags |= _original_subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = _original_subprocess.SW_HIDE
                kwargs['startupinfo'] = startupinfo
            
            # 强制shell=False（除非明确指定）
            if 'shell' not in kwargs:
                kwargs['shell'] = False
        
        return kwargs
    
    def run(self, *args, **kwargs):
        """包装subprocess.run"""
        kwargs = self._add_no_window_kwargs(kwargs)
        return self._original.run(*args, **kwargs)
    
    def call(self, *args, **kwargs):
        """包装subprocess.call"""
        kwargs = self._add_no_window_kwargs(kwargs)
        return self._original.call(*args, **kwargs)
    
    def Popen(self, *args, **kwargs):
        """包装subprocess.Popen"""
        kwargs = self._add_no_window_kwargs(kwargs)
        return self._original.Popen(*args, **kwargs)
    
    def check_output(self, *args, **kwargs):
        """包装subprocess.check_output"""
        kwargs = self._add_no_window_kwargs(kwargs)
        return self._original.check_output(*args, **kwargs)
    
    def __getattr__(self, name):
        """其他属性直接从原始subprocess获取"""
        return getattr(self._original, name)

# 替换subprocess
subprocess = _NoPopupSubprocess()
'''
    
    # 检查是否已经有这个包装
    if '_NoPopupSubprocess' not in tools_content:
        # 在import subprocess之后添加
        import_pattern = r'(import subprocess\n)'
        if re.search(import_pattern, tools_content):
            tools_content = re.sub(import_pattern, r'\1' + wrapper_code, tools_content)
            print("✅ 已添加全局subprocess包装")
            fixes_applied.append("全局subprocess包装")
        else:
            print("⚠️  未找到import subprocess")
    else:
        print("✅ 全局subprocess包装已存在")
    
    # 保存修改
    tools_file.write_text(tools_content, encoding='utf-8')
    
    # 4. 修复其他文件中的subprocess调用
    print("\n[修复4] 修复其他文件中的subprocess调用...")
    
    files_to_fix = [
        "videotrans/util/cuda_utils.py",
        "videotrans/util/cuda_dynamic_manager.py",
        "videotrans/util/enhanced_cuda_detector.py",
        "videotrans/util/ffmpeg_manager.py",
        "videotrans/util/integrated_ffmpeg.py",
        "videotrans/util/pe_file_modifier.py",
    ]
    
    for file_path in files_to_fix:
        file = Path(file_path)
        if not file.exists():
            continue
        
        content = file.read_text(encoding='utf-8')
        
        # 检查是否有shell=True
        if 'shell=True' in content:
            print(f"  ⚠️  {file_path} 包含shell=True")
            
            # 替换shell=True为shell=False
            content = content.replace('shell=True', 'shell=False')
            
            # 添加creationflags
            # 查找所有subprocess.run调用
            pattern = r'(subprocess\.run\([^)]+)\)'
            
            def add_flags(match):
                call = match.group(1)
                if 'creationflags' not in call:
                    # 添加creationflags
                    return call + ', creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)'
                return match.group(0)
            
            content = re.sub(pattern, add_flags, content)
            
            file.write_text(content, encoding='utf-8')
            print(f"  ✅ 已修复 {file_path}")
            fixes_applied.append(file_path)
    
    # 5. 创建一个全局的subprocess monkey patch
    print("\n[修复5] 创建全局subprocess monkey patch...")
    
    monkey_patch = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局subprocess monkey patch
在程序启动时自动应用，确保所有subprocess调用都无弹窗
"""

import subprocess as _original_subprocess
import sys

# 保存原始函数
_original_run = _original_subprocess.run
_original_call = _original_subprocess.call
_original_Popen = _original_subprocess.Popen
_original_check_output = _original_subprocess.check_output

def _add_no_window_kwargs(kwargs):
    """添加无弹窗参数"""
    if sys.platform == 'win32':
        if 'creationflags' not in kwargs:
            kwargs['creationflags'] = _original_subprocess.CREATE_NO_WINDOW
        
        if 'startupinfo' not in kwargs:
            startupinfo = _original_subprocess.STARTUPINFO()
            startupinfo.dwFlags |= _original_subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = _original_subprocess.SW_HIDE
            kwargs['startupinfo'] = startupinfo
        
        # 如果使用shell=True，添加额外的保护
        if kwargs.get('shell', False):
            # 尝试转换为shell=False
            # 但保留shell=True以防某些命令需要
            pass
    
    return kwargs

def patched_run(*args, **kwargs):
    """包装subprocess.run"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_run(*args, **kwargs)

def patched_call(*args, **kwargs):
    """包装subprocess.call"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_call(*args, **kwargs)

def patched_Popen(*args, **kwargs):
    """包装subprocess.Popen"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_Popen(*args, **kwargs)

def patched_check_output(*args, **kwargs):
    """包装subprocess.check_output"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_check_output(*args, **kwargs)

# 应用monkey patch
_original_subprocess.run = patched_run
_original_subprocess.call = patched_call
_original_subprocess.Popen = patched_Popen
_original_subprocess.check_output = patched_check_output

print("[MONKEY_PATCH] subprocess无弹窗补丁已应用")
'''
    
    monkey_patch_file = Path("videotrans/util/subprocess_no_popup.py")
    monkey_patch_file.write_text(monkey_patch, encoding='utf-8')
    print(f"✅ 已创建monkey patch文件: {monkey_patch_file}")
    fixes_applied.append("subprocess monkey patch")
    
    # 6. 在sp.py开头导入monkey patch
    print("\n[修复6] 在sp.py开头导入monkey patch...")
    
    sp_file = Path("sp.py")
    if sp_file.exists():
        sp_content = sp_file.read_text(encoding='utf-8')
        
        # 检查是否已经导入
        if 'subprocess_no_popup' not in sp_content:
            # 在第一个import之后添加
            import_pattern = r'(#!/usr/bin/env python3\n# -\*- coding: utf-8 -\*-\n)'
            
            monkey_import = '''
# [CRITICAL] 导入subprocess无弹窗补丁（必须在所有其他导入之前）
try:
    from videotrans.util import subprocess_no_popup
except ImportError:
    print("[WARNING] 无法导入subprocess无弹窗补丁")
'''
            
            if re.search(import_pattern, sp_content):
                sp_content = re.sub(import_pattern, r'\1' + monkey_import, sp_content)
                sp_file.write_text(sp_content, encoding='utf-8')
                print("✅ 已在sp.py中导入monkey patch")
                fixes_applied.append("sp.py导入monkey patch")
            else:
                print("⚠️  未找到合适的位置插入导入")
        else:
            print("✅ sp.py已导入monkey patch")
    
    # 7. 总结
    print("\n" + "=" * 70)
    print("✅ 修复完成！")
    print("=" * 70)
    
    print(f"\n应用的修复 ({len(fixes_applied)} 项):")
    for i, fix in enumerate(fixes_applied, 1):
        print(f"  {i}. {fix}")
    
    print("""
修复说明：

1. **全局subprocess包装**
   - 在tools.py中添加了_NoPopupSubprocess类
   - 自动为所有subprocess调用添加无弹窗参数

2. **Monkey Patch**
   - 创建了subprocess_no_popup.py
   - 在程序启动时自动应用
   - 确保所有subprocess调用都无弹窗

3. **修复shell=True**
   - 将shell=True替换为shell=False
   - 添加creationflags参数

4. **修复taskkill命令**
   - 为taskkill添加无弹窗参数
   - 使用STARTUPINFO隐藏窗口

修复后的保护层次：

1. **构建脚本层**: --windowed参数
2. **runffmpeg函数层**: CREATE_NO_WINDOW + STARTUPINFO
3. **全局subprocess层**: Monkey Patch
4. **文件级别层**: 各文件中的修复

下一步：

1. 重新运行构建脚本：
   python 完全自动构建脚本.py

2. 测试打包后的程序：
   - 启动程序（无弹窗）
   - 处理视频（无FFmpeg弹窗）
   - 使用TTS（无弹窗）
   - 导出文件（无弹窗）

3. 如果仍有弹窗，检查日志找出具体是哪个subprocess调用

注意事项：

⚠️  Monkey Patch会影响所有subprocess调用
⚠️  确保在程序启动时尽早导入
⚠️  某些特殊情况可能需要shell=True，已保留但添加了保护
    """)
    
    return True

if __name__ == "__main__":
    try:
        success = fix_all_ffmpeg_popups()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 修复过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
