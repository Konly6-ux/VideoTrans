#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试视频处理功能的脚本
直接调用处理函数，模拟点击"开始处理"按钮
"""

import sys
import os
import time
from pathlib import Path

# 添加当前目录到Python路径
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())

def test_video_processing():
    """测试视频处理功能"""
    print("[START] 开始测试视频处理功能...")
    
    try:
        # 导入必要的模块
        from PySide6.QtWidgets import QApplication
        from sp import EnhancedMainWindow
        
        # 创建应用程序
        app = QApplication.instance()
        if not app:
            app = QApplication([])
        
        # 创建主窗口
        print("[MOBILE] 创建主窗口...")
        window = EnhancedMainWindow()
        
        # 设置测试参数
        print("⚙️ 设置测试参数...")
        
        # 设置输入视频
        test_video = Path("test_video.mp4")
        if not test_video.exists():
            print("[ERROR] 测试视频不存在，请先创建 test_video.mp4")
            return False
        
        # 直接设置属性，模拟选择文件
        window.current_video_path = str(test_video)
        window.current_subtitle_path = None
        
        # 设置输出目录
        output_dir = Path("test_output")
        output_dir.mkdir(exist_ok=True)
        window.current_output_dir = str(output_dir)
        
        # 设置处理参数
        window.settings = {
            'source_language': '自动检测',
            'target_language': '中文简',
            'translation_model': 'Google翻译(免费)',
            'recognition_model': 'Faster-Whisper(本地)',
            'recognition_submodel': 'tiny',
            'subtitle_model': '正常',
            'voice_model': 'Edge-TTS(免费)',
            'voice_role': '中文-女-晓晓(Xiaoxiao)',
            'voice_rate': 0,
            'voice_silence': 200,
            'video_settings': {
                'extract_frames': False,
                'speed_change': False,
                'video_sharpening': False,
                'denoise_audio': False,
                'smart_audio_enhance': False,
                'frame_rate': 30,
                'speed_factor': 1.0,
                'output_format': 'mp4'
            },
            'cuda_settings': {
                'use_cuda': False,
                'device': 'cpu',
                'compute_type': 'float32'
            }
        }
        
        print("[OK] 参数设置完成")
        
        # 测试环境检查功能
        print("\n[SEARCH] 测试环境检查功能...")
        if hasattr(window, 'check_and_fix_environment'):
            env_ok, errors = window.check_and_fix_environment()
            if env_ok:
                print("[OK] 环境检查通过")
            else:
                print(f"[ERROR] 环境检查失败: {errors}")
                # 不要停止，继续测试
        
        # 创建处理配置
        print("\n[PACKAGE] 创建处理配置...")
        
        # 模拟单文件处理
        tasks = [{
            'name': 'test_video',
            'video_path': str(test_video),
            'subtitle_path': None
        }]
        
        # 创建处理线程
        print("\n[CINEMA] 创建处理线程...")
        from sp import MultiTaskProcessingThread
        
        processing_thread = MultiTaskProcessingThread(
            tasks=tasks,
            output_dir=str(output_dir),
            settings=window.settings
        )
        
        # 连接信号
        def on_progress(msg):
            print(f"   {msg}")
        
        def on_finished(success, msg):
            print(f"\n{'[OK]' if success else '[ERROR]'} 处理完成: {msg}")
        
        processing_thread.progress_updated.connect(on_progress)
        processing_thread.all_finished.connect(on_finished)
        
        # 启动处理
        print("\n[START] 启动视频处理...")
        processing_thread.start()
        
        # 等待处理完成（最多30秒）
        start_time = time.time()
        while processing_thread.isRunning() and (time.time() - start_time) < 30:
            app.processEvents()
            time.sleep(0.1)
        
        if processing_thread.isRunning():
            print("\n⏱️ 处理超时（30秒）")
            processing_thread.stop()
            return False
        
        # 检查输出文件
        print("\n📂 检查输出文件...")
        output_files = list(output_dir.glob("**/*"))
        if output_files:
            print(f"[OK] 找到 {len(output_files)} 个输出文件:")
            for file in output_files[:5]:  # 只显示前5个
                print(f"   - {file.relative_to(output_dir)}")
            return True
        else:
            print("[ERROR] 没有生成输出文件")
            return False
        
    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("="*60)
    print("🧪 Mimi定制版1.0 视频处理功能测试")
    print("="*60)
    
    # 检查测试视频
    if not Path("test_video.mp4").exists():
        print("[WARN] 测试视频不存在，创建测试视频...")
        os.system("ffmpeg -f lavfi -i testsrc=duration=5:size=320x240:rate=30 -c:v libx264 -preset ultrafast test_video.mp4 -y")
    
    # 运行测试
    success = test_video_processing()
    
    print("\n" + "="*60)
    if success:
        print("[SUCCESS] 视频处理功能测试通过！")
        print("[OK] 程序可以正常处理视频")
    else:
        print("[ERROR] 视频处理功能测试失败")
        print("📋 请检查错误信息并修复")
    print("="*60)

if __name__ == "__main__":
    main() 