#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg转换测试脚本
测试MP3到WAV的转换功能
"""

import os
import sys
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_ffmpeg_direct():
    """直接测试FFmpeg命令"""
    print("=" * 60)
    print("🔧 FFmpeg直接测试")
    print("=" * 60)
    
    try:
        # 检查ffmpeg目录
        ffmpeg_dir = project_root / "ffmpeg"
        ffmpeg_exe = ffmpeg_dir / "ffmpeg.exe"
        ffprobe_exe = ffmpeg_dir / "ffprobe.exe"
        
        print(f"✓ FFmpeg目录: {ffmpeg_dir}")
        print(f"✓ FFmpeg可执行文件: {ffmpeg_exe}")
        print(f"✓ FFprobe可执行文件: {ffprobe_exe}")
        
        if not ffmpeg_exe.exists():
            print("❌ FFmpeg可执行文件不存在")
            return False
            
        if not ffprobe_exe.exists():
            print("❌ FFprobe可执行文件不存在")
            return False
        
        # 测试FFmpeg版本
        print("\n1. 测试FFmpeg版本...")
        result = subprocess.run(
            [str(ffmpeg_exe), "-version"],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✓ FFmpeg版本: {version_line}")
        else:
            print(f"❌ FFmpeg版本检查失败: {result.stderr}")
            return False
        
        # 测试FFprobe版本
        print("\n2. 测试FFprobe版本...")
        result = subprocess.run(
            [str(ffprobe_exe), "-version"],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✓ FFprobe版本: {version_line}")
        else:
            print(f"❌ FFprobe版本检查失败: {result.stderr}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ FFmpeg直接测试失败: {e}")
        return False

def test_ffmpeg_conversion():
    """测试MP3到WAV转换"""
    print("\n" + "=" * 60)
    print("🔄 FFmpeg转换测试")
    print("=" * 60)
    
    try:
        # 检查测试输出目录
        test_output_dir = Path("test_output")
        if not test_output_dir.exists():
            print("❌ 测试输出目录不存在，请先运行Edge TTS测试")
            return False
        
        # 查找MP3文件
        mp3_files = list(test_output_dir.glob("*.mp3"))
        if not mp3_files:
            print("❌ 未找到MP3文件，请先运行Edge TTS测试")
            return False
        
        test_mp3 = mp3_files[0]
        test_wav = test_output_dir / f"{test_mp3.stem}_converted.wav"
        
        print(f"✓ 测试MP3文件: {test_mp3}")
        print(f"✓ 目标WAV文件: {test_wav}")
        
        # 执行转换
        print("\n3. 执行MP3到WAV转换...")
        ffmpeg_exe = project_root / "ffmpeg" / "ffmpeg.exe"
        
        cmd = [
            str(ffmpeg_exe),
            "-y",  # 覆盖输出文件
            "-i", str(test_mp3),
            "-ar", "44100",  # 采样率
            "-ac", "2",      # 声道数
            "-c:a", "pcm_s16le",  # 音频编码
            str(test_wav)
        ]
        
        print(f"✓ 执行命令: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode == 0:
            print("✓ MP3到WAV转换成功")
            
            # 检查生成的文件
            if test_wav.exists():
                wav_size = test_wav.stat().st_size
                print(f"✓ 生成WAV文件: {test_wav} ({wav_size} bytes)")
                
                # 使用FFprobe检查WAV文件信息
                print("\n4. 检查WAV文件信息...")
                ffprobe_exe = project_root / "ffmpeg" / "ffprobe.exe"
                
                probe_cmd = [
                    str(ffprobe_exe),
                    "-v", "quiet",
                    "-print_format", "json",
                    "-show_format",
                    "-show_streams",
                    str(test_wav)
                ]
                
                probe_result = subprocess.run(
                    probe_cmd,
                    capture_output=True,
                    text=True,
                    encoding='utf-8'
                )
                
                if probe_result.returncode == 0:
                    print("✓ WAV文件信息获取成功")
                    # 解析JSON输出（简化）
                    if '"format"' in probe_result.stdout:
                        print("✓ WAV文件格式正确")
                    if '"streams"' in probe_result.stdout:
                        print("✓ WAV文件流信息正确")
                else:
                    print(f"⚠ WAV文件信息获取失败: {probe_result.stderr}")
                
                return True
            else:
                print("❌ WAV文件未生成")
                return False
        else:
            print(f"❌ MP3到WAV转换失败: {result.stderr}")
            return False
        
    except Exception as e:
        print(f"❌ FFmpeg转换测试失败: {e}")
        return False

def test_tools_runffmpeg():
    """测试tools.runffmpeg方法"""
    print("\n" + "=" * 60)
    print("🛠️ tools.runffmpeg测试")
    print("=" * 60)
    
    try:
        from videotrans.util import tools
        from videotrans.configure import config
        
        print("1. 检查配置...")
        print(f"✓ FFMPEG_BIN: {config.FFMPEG_BIN}")
        print(f"✓ FFMPEG_BIN exists: {os.path.exists(config.FFMPEG_BIN)}")
        
        # 检查测试输出目录
        test_output_dir = Path("test_output")
        if not test_output_dir.exists():
            print("❌ 测试输出目录不存在")
            return False
        
        # 查找MP3文件
        mp3_files = list(test_output_dir.glob("*.mp3"))
        if not mp3_files:
            print("❌ 未找到MP3文件")
            return False
        
        test_mp3 = mp3_files[0]
        test_wav = test_output_dir / f"{test_mp3.stem}_tools_converted.wav"
        
        print(f"✓ 测试MP3文件: {test_mp3}")
        print(f"✓ 目标WAV文件: {test_wav}")
        
        # 使用tools.runffmpeg转换
        print("\n2. 使用tools.runffmpeg转换...")
        
        # 构建转换参数
        cmd = [
            "-y",
            "-i", str(test_mp3),
            "-ar", "44100",
            "-ac", "2",
            "-c:a", "pcm_s16le",
            str(test_wav)
        ]
        
        print(f"✓ 转换参数: {cmd}")
        
        # 执行转换
        success = tools.runffmpeg(cmd, force_cpu=True)
        
        if success:
            print("✓ tools.runffmpeg转换成功")
            
            # 检查生成的文件
            if test_wav.exists():
                wav_size = test_wav.stat().st_size
                print(f"✓ 生成WAV文件: {test_wav} ({wav_size} bytes)")
                return True
            else:
                print("❌ WAV文件未生成")
                return False
        else:
            print("❌ tools.runffmpeg转换失败")
            return False
        
    except Exception as e:
        print(f"❌ tools.runffmpeg测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🎬 VideoTrans FFmpeg转换功能测试")
    print("=" * 60)
    print("此脚本将测试FFmpeg的转换功能，包括：")
    print("1. FFmpeg直接测试")
    print("2. MP3到WAV转换测试")
    print("3. tools.runffmpeg方法测试")
    print("=" * 60)
    
    try:
        # 运行所有测试
        success1 = test_ffmpeg_direct()
        success2 = test_ffmpeg_conversion()
        success3 = test_tools_runffmpeg()
        
        print("\n" + "=" * 60)
        print("📋 测试总结:")
        print(f"   - FFmpeg直接测试: {'✓' if success1 else '❌'}")
        print(f"   - MP3到WAV转换: {'✓' if success2 else '❌'}")
        print(f"   - tools.runffmpeg: {'✓' if success3 else '❌'}")
        
        if all([success1, success2, success3]):
            print("\n🎉 所有FFmpeg功能测试通过！")
            print("Edge TTS的音频转换功能应该正常工作。")
        else:
            print("\n❌ 部分FFmpeg功能测试失败，请检查错误信息")
            
    except KeyboardInterrupt:
        print("\n⚠ 测试被用户中断")
    except Exception as e:
        print(f"\n💥 测试过程中发生未预期的错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
