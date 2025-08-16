
# 综合测试脚本
import os
import sys
import subprocess
from pathlib import Path

def run_comprehensive_test():
    """运行综合测试"""
    print("[START] 开始综合测试...")
    
    tests = [
        ("系统兼容性", test_system_compatibility),
        ("依赖检查", test_dependencies),
        ("模型加载", test_model_loading),
        ("音频处理", test_audio_processing),
        ("TTS功能", test_tts_functionality),
        ("视频处理", test_video_processing)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            test_func()
            print(f"[OK] {test_name} 通过")
            results.append((test_name, True))
        except Exception as e:
            print(f"[ERROR] {test_name} 失败: {e}")
            results.append((test_name, False))
    
    return results

def test_system_compatibility():
    """测试系统兼容性"""
    import platform
    print(f"系统: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version}")

def test_dependencies():
    """测试依赖"""
    required_packages = ['PySide6', 'torch', 'faster-whisper', 'requests']
    for package in required_packages:
        __import__(package.replace('-', '_'))

def test_model_loading():
    """测试模型加载"""
    import faster_whisper
    model = faster_whisper.WhisperModel("base", device="cpu")

def test_audio_processing():
    """测试音频处理"""
    # 检查ffmpeg
    result = subprocess.run(['ffmpeg', '-version'], capture_output=True)
    if result.returncode != 0:
        raise Exception("ffmpeg未安装")

def test_tts_functionality():
    """测试TTS功能"""
    import asyncio
    import edge_tts
    
    async def test_tts():
        communicate = edge_tts.Communicate("测试", "zh-CN-XiaoxiaoNeural")
        await communicate.save("test_output.mp3")
    
    asyncio.run(test_tts())

def test_video_processing():
    """测试视频处理"""
    # 创建测试视频
    test_video = "test_video.mp4"
    if not Path(test_video).exists():
        # 创建简单的测试视频
        cmd = ['ffmpeg', '-y', '-f', 'lavfi', '-i', 'testsrc=duration=5:size=320x240:rate=1',
               '-f', 'lavfi', '-i', 'sine=frequency=1000:duration=5', test_video]
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode != 0:
            raise Exception("测试视频创建失败")

if __name__ == "__main__":
    results = run_comprehensive_test()
    success_count = sum(1 for _, success in results if success)
    print(f"测试结果: {success_count}/{len(results)} 通过")
