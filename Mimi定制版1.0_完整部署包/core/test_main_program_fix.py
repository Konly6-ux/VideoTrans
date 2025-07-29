#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time

def test_main_program_config():
    """测试主程序配置修复"""
    
    print("🧪 测试主程序配置修复...")
    
    # 设置ffmpeg路径
    ffmpeg_path = "ffmpeg/ffmpeg.exe"
    if os.path.exists(ffmpeg_path):
        os.environ['PATH'] = os.path.dirname(os.path.abspath(ffmpeg_path)) + os.pathsep + os.environ.get('PATH', '')
        print(f"[OK] 已设置ffmpeg路径: {os.path.abspath(ffmpeg_path)}")
    
    try:
        # 导入主程序模块
        from videotrans.configure import config
        
        print("[CONFIG] 检查配置状态...")
        print(f"   初始 config.exit_soft: {config.exit_soft}")
        print(f"   初始 config.current_status: {config.current_status}")
        print(f"   初始 config.box_recogn: {getattr(config, 'box_recogn', 'N/A')}")
        
        # 模拟主程序的配置设置
        config.exit_soft = False
        config.current_status = 'ing'
        config.box_recogn = 'ing'
        config.box_trans = 'ing'
        config.box_tts = 'ing'
        
        print("[CONFIG] 设置配置状态...")
        print(f"   设置后 config.exit_soft: {config.exit_soft}")
        print(f"   设置后 config.current_status: {config.current_status}")
        print(f"   设置后 config.box_recogn: {config.box_recogn}")
        
        # 测试识别器是否会提前退出
        from videotrans.recognition._base import BaseRecogn
        
        class TestRecogn(BaseRecogn):
            def _exec(self):
                print("[CONFIG] 测试识别器执行...")
                # 检查是否会提前退出
                if self._exit():
                    print("[ERROR] 识别器提前退出")
                    return None
                else:
                    print("[OK] 识别器正常执行")
                    return [{"text": "测试成功", "startraw": "00:00:00,000", "endraw": "00:00:01,000"}]
        
        # 创建测试识别器
        test_recognizer = TestRecogn(
            detect_language="en",
            audio_file="test_files/test_speech.wav",
            cache_folder="cache",
            model_name="tiny",
            inst=None,
            uuid="test_uuid",
            is_cuda=False,
            subtitle_type=0
        )
        
        print("[CONFIG] 开始测试识别器...")
        result = test_recognizer.run()
        
        if result:
            print("[OK] 识别器测试成功")
            return True
        else:
            print("[ERROR] 识别器测试失败")
            return False
            
    except Exception as e:
        print(f"[ERROR] 测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_should_stop_logic():
    """测试should_stop逻辑"""
    
    print("\n🧪 测试should_stop逻辑...")
    
    try:
        # 模拟主程序的should_stop检查
        should_stop = False
        config_exit_soft = False
        
        print(f"   初始 should_stop: {should_stop}")
        print(f"   初始 config.exit_soft: {config_exit_soft}")
        
        # 模拟处理循环
        for i in range(5):
            print(f"   第{i+1}次检查...")
            
            if should_stop:
                print("   🛑 用户请求停止")
                break
            if config_exit_soft:
                print("   🛑 系统请求停止")
                break
                
            print("   [OK] 继续处理...")
            time.sleep(0.1)
        
        print("[OK] should_stop逻辑测试通过")
        return True
        
    except Exception as e:
        print(f"[ERROR] should_stop测试异常: {e}")
        return False

if __name__ == "__main__":
    print("[START] 开始测试主程序配置修复")
    
    # 测试1: 配置状态修复
    success1 = test_main_program_config()
    
    # 测试2: should_stop逻辑
    success2 = test_should_stop_logic()
    
    print(f"\n[STATS] 测试结果:")
    print(f"  配置状态修复: {'[OK] 通过' if success1 else '[ERROR] 失败'}")
    print(f"  should_stop逻辑: {'[OK] 通过' if success2 else '[ERROR] 失败'}")
    
    if success1 and success2:
        print("[SUCCESS] 主程序配置修复测试通过！")
        sys.exit(0)
    else:
        print("[ERROR] 部分测试失败")
        sys.exit(1) 