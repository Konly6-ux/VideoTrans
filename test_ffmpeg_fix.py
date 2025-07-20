#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg修复测试脚本
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_ffmpeg_basic():
    """测试基本FFmpeg功能"""
    print("🧪 测试基本FFmpeg功能...")
    
    try:
        from videotrans.util import tools
        
        # 测试ffmpeg版本
        result = tools.runffmpeg(['-version'])
        if result:
            print("✅ ffmpeg基本功能正常")
            return True
        else:
            print("❌ ffmpeg基本功能异常")
            return False
            
    except Exception as e:
        print(f"❌ ffmpeg测试失败: {str(e)}")
        return False

def test_ffprobe():
    """测试ffprobe功能"""
    print("\n🧪 测试ffprobe功能...")
    
    try:
        from videotrans.util import tools
        
        # 创建测试视频文件
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as f:
            test_video = f.name
            # 写入一些假数据
            f.write(b"fake video data")
        
        try:
            # 测试ffprobe
            cmd = [
                '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0',
                test_video
            ]
            
            result = tools.runffprobe(cmd)
            print(f"✅ ffprobe测试结果: {result}")
            return True
            
        finally:
            # 清理测试文件
            if os.path.exists(test_video):
                os.unlink(test_video)
                
    except Exception as e:
        print(f"❌ ffprobe测试失败: {str(e)}")
        return False

def test_concat_demuxer():
    """测试concat demuxer功能"""
    print("\n🧪 测试concat demuxer功能...")
    
    try:
        from videotrans.util import tools
        
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # 创建测试视频文件
            test_video = temp_path / "test.mp4"
            test_video.write_bytes(b"fake video content")
            
            # 创建concat文件列表
            concat_file = temp_path / "list.txt"
            with open(concat_file, 'w', encoding='utf-8') as f:
                f.write(f"file '{test_video}'\n")
                f.write(f"file '{test_video}'\n")
            
            # 测试concat命令
            output_file = temp_path / "output.mp4"
            
            cmd = [
                '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', str(concat_file),
                '-c:v', 'copy',
                str(output_file)
            ]
            
            result = tools.runffmpeg(cmd)
            if result and output_file.exists():
                print("✅ concat demuxer测试成功")
                return True
            else:
                print("❌ concat demuxer测试失败")
                return False
                
    except Exception as e:
        print(f"❌ concat demuxer测试失败: {str(e)}")
        return False

def test_setpts_filter():
    """测试setpts滤镜功能"""
    print("\n🧪 测试setpts滤镜功能...")
    
    try:
        from videotrans.util import tools
        
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # 创建测试视频文件
            test_video = temp_path / "test.mp4"
            test_video.write_bytes(b"fake video content")
            
            # 测试setpts命令
            output_file = temp_path / "output.mp4"
            
            cmd = [
                '-y',
                '-i', str(test_video),
                '-filter:v', 'setpts=PTS/2.0',
                '-c:v', 'libx264',
                '-crf', '23',
                '-preset', 'fast',
                str(output_file)
            ]
            
            result = tools.runffmpeg(cmd)
            if result and output_file.exists():
                print("✅ setpts滤镜测试成功")
                return True
            else:
                print("❌ setpts滤镜测试失败")
                return False
                
    except Exception as e:
        print(f"❌ setpts滤镜测试失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始FFmpeg修复测试")
    print("=" * 40)
    
    # 运行测试
    tests = [
        ("基本FFmpeg功能", test_ffmpeg_basic),
        ("ffprobe功能", test_ffprobe),
        ("concat demuxer", test_concat_demuxer),
        ("setpts滤镜", test_setpts_filter)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 运行测试: {test_name}")
        print("-" * 20)
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} 通过")
            else:
                print(f"❌ {test_name} 失败")
        except Exception as e:
            print(f"❌ {test_name} 异常: {str(e)}")
    
    print("\n" + "=" * 40)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有FFmpeg测试通过！修复成功")
        return True
    else:
        print("⚠️ 部分FFmpeg测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 