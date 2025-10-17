#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PE文件修改器 - 修改FFmpeg可执行文件的PE头，设置为无窗口版本
"""

import os
import sys
import shutil
import struct
from pathlib import Path
from typing import Optional, Tuple

# PE文件常量
IMAGE_SUBSYSTEM_WINDOWS_GUI = 2
IMAGE_SUBSYSTEM_WINDOWS_CUI = 3

class PEFileModifier:
    """PE文件修改器类"""
    
    def __init__(self):
        self.current_dir = Path(__file__).parent.parent.parent
        
    def find_ffmpeg_executables(self) -> Tuple[Optional[Path], Optional[Path]]:
        """查找FFmpeg可执行文件"""
        ffmpeg_paths = [
            self.current_dir / "ffmpeg" / "ffmpeg.exe",
            self.current_dir / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffmpeg.exe",
            self.current_dir / "ffmpeg.exe",
        ]
        
        ffprobe_paths = [
            self.current_dir / "ffmpeg" / "ffprobe.exe",
            self.current_dir / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffprobe.exe",
            self.current_dir / "ffprobe.exe",
        ]
        
        ffmpeg_path = None
        ffprobe_path = None
        
        for path in ffmpeg_paths:
            if path.exists():
                ffmpeg_path = path
                print(f"[PE] 找到FFmpeg: {ffmpeg_path}")
                break
                
        for path in ffprobe_paths:
            if path.exists():
                ffprobe_path = path
                print(f"[PE] 找到FFprobe: {ffprobe_path}")
                break
        
        return ffmpeg_path, ffprobe_path
    
    def read_pe_subsystem(self, file_path: Path) -> Optional[int]:
        """读取PE文件的子系统类型"""
        try:
            with open(file_path, 'rb') as f:
                # 读取DOS头
                dos_header = f.read(64)
                if len(dos_header) < 64 or dos_header[:2] != b'MZ':
                    print(f"[PE] 错误: {file_path.name} 不是有效的PE文件")
                    return None
                
                # 获取PE头偏移
                pe_offset = struct.unpack('<I', dos_header[60:64])[0]
                
                # 跳转到PE头
                f.seek(pe_offset)
                pe_signature = f.read(4)
                if pe_signature != b'PE\x00\x00':
                    print(f"[PE] 错误: {file_path.name} PE签名无效")
                    return None
                
                # 读取文件头
                file_header = f.read(20)
                if len(file_header) < 20:
                    print(f"[PE] 错误: {file_path.name} 文件头读取失败")
                    return None
                
                # 读取可选头
                optional_header_size = struct.unpack('<H', file_header[16:18])[0]
                optional_header = f.read(optional_header_size)
                
                # 查找子系统字段
                if len(optional_header) >= 68:
                    subsystem = struct.unpack('<H', optional_header[66:68])[0]
                    return subsystem
                else:
                    print(f"[PE] 错误: {file_path.name} 可选头太小")
                    return None
                    
        except Exception as e:
            print(f"[PE] 读取 {file_path.name} 子系统失败: {e}")
            return None
    
    def modify_pe_subsystem(self, file_path: Path, target_subsystem: int) -> bool:
        """修改PE文件的子系统类型"""
        try:
            # 创建备份
            backup_path = file_path.with_suffix('.exe.backup')
            if not backup_path.exists():
                shutil.copy2(file_path, backup_path)
                print(f"[PE] 已创建备份: {backup_path}")
            
            # 读取当前子系统
            current_subsystem = self.read_pe_subsystem(file_path)
            if current_subsystem is None:
                return False
            
            if current_subsystem == target_subsystem:
                print(f"[PE] {file_path.name} 已经是目标子系统类型: {target_subsystem}")
                return True
            
            print(f"[PE] 当前子系统: {current_subsystem}, 目标子系统: {target_subsystem}")
            
            # 修改文件
            with open(file_path, 'r+b') as f:
                # 读取DOS头
                dos_header = f.read(64)
                if len(dos_header) < 64 or dos_header[:2] != b'MZ':
                    print(f"[PE] 错误: {file_path.name} 不是有效的PE文件")
                    return False
                
                # 获取PE头偏移
                pe_offset = struct.unpack('<I', dos_header[60:64])[0]
                
                # 跳转到PE头
                f.seek(pe_offset)
                pe_signature = f.read(4)
                if pe_signature != b'PE\x00\x00':
                    print(f"[PE] 错误: {file_path.name} PE签名无效")
                    return False
                
                # 读取文件头
                file_header = f.read(20)
                if len(file_header) < 20:
                    print(f"[PE] 错误: {file_path.name} 文件头读取失败")
                    return False
                
                # 读取可选头
                optional_header_size = struct.unpack('<H', file_header[16:18])[0]
                optional_header = f.read(optional_header_size)
                
                # 修改子系统字段
                if len(optional_header) >= 68:
                    # 修改子系统字段
                    modified_header = bytearray(optional_header)
                    modified_header[66:68] = struct.pack('<H', target_subsystem)
                    
                    # 写回文件
                    f.seek(pe_offset + 24 + 66)  # PE头 + 文件头 + 子系统偏移
                    f.write(modified_header[66:68])
                    
                    print(f"[PE] 成功修改 {file_path.name} 子系统为: {target_subsystem}")
                    return True
                else:
                    print(f"[PE] 错误: {file_path.name} 可选头太小")
                    return False
                    
        except Exception as e:
            print(f"[PE] 修改 {file_path.name} 子系统失败: {e}")
            return False
    
    def create_ffmpeg_wrapper(self) -> bool:
        """创建FFmpeg包装器"""
        try:
            wrapper_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg包装器 - 无窗口版本
"""

import os
import sys
import subprocess
import ctypes
from pathlib import Path

# 设置无窗口标志
CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008

def run_ffmpeg_no_window(*args):
    """运行FFmpeg命令，无窗口显示"""
    try:
        # 获取FFmpeg路径
        current_dir = Path(__file__).parent
        ffmpeg_path = current_dir / "ffmpeg.exe"
        
        if not ffmpeg_path.exists():
            print("错误: 找不到ffmpeg.exe")
            return False
        
        # 构建命令
        cmd = [str(ffmpeg_path)] + list(args)
        
        # 设置启动信息
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 0  # SW_HIDE
        
        # 执行命令
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS,
            startupinfo=startupinfo
        )
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"FFmpeg执行错误: {e}")
        return False

if __name__ == "__main__":
    # 直接传递参数给FFmpeg
    if len(sys.argv) > 1:
        success = run_ffmpeg_no_window(*sys.argv[1:])
        sys.exit(0 if success else 1)
    else:
        print("用法: ffmpeg_wrapper.py [ffmpeg参数...]")
        sys.exit(1)
'''
            
            wrapper_path = self.current_dir / "ffmpeg" / "ffmpeg_wrapper.py"
            with open(wrapper_path, 'w', encoding='utf-8') as f:
                f.write(wrapper_content)
            
            print(f"[PE] 已创建FFmpeg包装器: {wrapper_path}")
            return True
            
        except Exception as e:
            print(f"[PE] 创建FFmpeg包装器失败: {e}")
            return False
    
    def apply_pe_modifications(self) -> bool:
        """应用PE文件修改"""
        print("[PE] 开始应用PE文件修改...")
        
        # 查找FFmpeg可执行文件
        ffmpeg_path, ffprobe_path = self.find_ffmpeg_executables()
        
        if not ffmpeg_path and not ffprobe_path:
            print("[PE] 错误: 找不到FFmpeg可执行文件")
            return False
        
        success_count = 0
        
        # 修改FFmpeg
        if ffmpeg_path:
            print(f"[PE] 修改FFmpeg: {ffmpeg_path}")
            if self.modify_pe_subsystem(ffmpeg_path, IMAGE_SUBSYSTEM_WINDOWS_GUI):
                success_count += 1
        
        # 修改FFprobe
        if ffprobe_path:
            print(f"[PE] 修改FFprobe: {ffprobe_path}")
            if self.modify_pe_subsystem(ffprobe_path, IMAGE_SUBSYSTEM_WINDOWS_GUI):
                success_count += 1
        
        # 创建包装器
        if self.create_ffmpeg_wrapper():
            success_count += 1
        
        print(f"[PE] PE文件修改完成，成功修改 {success_count} 个文件")
        return success_count > 0

def apply_pe_modifications():
    """应用PE文件修改的便捷函数"""
    modifier = PEFileModifier()
    return modifier.apply_pe_modifications()

if __name__ == "__main__":
    apply_pe_modifications() 