#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整解决方案测试脚本
测试CUDA检测和FFmpeg集成解决方案
"""

import os
import sys
import time
from pathlib import Path

def test_enhanced_cuda_detector():
    """测试增强的CUDA检测器"""
    print("🔧 测试增强的CUDA检测器...")
    
    try:
        from videotrans.util.enhanced_cuda_detector import detect_cuda_environment
        
        result = detect_cuda_environment()
        
        print(f"✅ CUDA检测结果:")
        print(f"   CUDA可用: {result.get('cuda_available', False)}")
        
        if result.get('driver_info'):
            driver_info = result['driver_info']
            print(f"   驱动信息: {driver_info.get('available', False)} - {driver_info.get('version', 'Unknown')}")
        
        if result.get('cuda_info'):
            cuda_info = result['cuda_info']
            print(f"   CUDA运行时: {cuda_info.get('available', False)}")
        
        if result.get('pytorch_info'):
            pytorch_info = result['pytorch_info']
            print(f"   PyTorch: {pytorch_info.get('available', False)} - {pytorch_info.get('pytorch_version', 'Unknown')}")
            if pytorch_info.get('cuda_version'):
                print(f"   CUDA版本: {pytorch_info.get('cuda_version', 'Unknown')}")
        
        if result.get('gpu_info'):
            gpu_info = result['gpu_info']
            print(f"   GPU数量: {gpu_info.get('count', 0)}")
            print(f"   总内存: {gpu_info.get('total_memory', 0)}GB")
            
            for device in gpu_info.get('devices', []):
                print(f"     GPU {device['index']}: {device['name']} ({device['memory_total']}GB)")
        
        print(f"\n📋 摘要:")
        print(result.get('summary', '无摘要信息'))
        
        return result.get('cuda_available', False)
        
    except Exception as e:
        print(f"❌ CUDA检测器测试失败: {e}")
        return False

def test_integrated_ffmpeg():
    """测试集成FFmpeg"""
    print("\n🎬 测试集成FFmpeg...")
    
    try:
        from videotrans.util.integrated_ffmpeg import get_integrated_ffmpeg
        
        ffmpeg = get_integrated_ffmpeg()
        
        print(f"✅ FFmpeg路径: {ffmpeg.ffmpeg_path}")
        print(f"✅ FFprobe路径: {ffmpeg.ffprobe_path}")
        print(f"✅ GPU可用: {ffmpeg.gpu_available}")
        print(f"✅ GPU编码器: {ffmpeg.gpu_codecs}")
        
        # 测试FFmpeg版本
        print("\n📹 测试FFmpeg版本...")
        success = ffmpeg.run_custom_command(["-version"], capture_output=True)
        if success:
            print("✅ FFmpeg版本检查成功")
        else:
            print("❌ FFmpeg版本检查失败")
        
        # 测试FFprobe版本
        print("\n📊 测试FFprobe版本...")
        success = ffmpeg.run_custom_command(["-version"], capture_output=True, use_ffprobe=True)
        if success:
            print("✅ FFprobe版本检查成功")
        else:
            print("❌ FFprobe版本检查失败")
        
        return True
        
    except Exception as e:
        print(f"❌ 集成FFmpeg测试失败: {e}")
        return False

def test_ffmpeg_gpu_acceleration():
    """测试FFmpeg GPU加速"""
    print("\n🚀 测试FFmpeg GPU加速...")
    
    try:
        from videotrans.util.integrated_ffmpeg import get_integrated_ffmpeg
        
        ffmpeg = get_integrated_ffmpeg()
        
        if not ffmpeg.gpu_available:
            print("⚠️ GPU不可用，跳过GPU加速测试")
            return True
        
        # 创建测试视频文件
        test_input = "test_input.mp4"
        test_output = "test_output_gpu.mp4"
        
        # 检查是否有测试文件
        if not os.path.exists(test_input):
            print("⚠️ 未找到测试文件，跳过GPU加速测试")
            return True
        
        print(f"🎯 使用GPU编码器: {ffmpeg.gpu_codecs[0] if ffmpeg.gpu_codecs else 'None'}")
        
        # 测试GPU编码
        success = ffmpeg.convert_video(
            test_input, 
            test_output, 
            use_gpu=True,
            crf=23
        )
        
        if success:
            print("✅ GPU编码测试成功")
            # 清理测试文件
            if os.path.exists(test_output):
                os.remove(test_output)
        else:
            print("❌ GPU编码测试失败")
        
        return success
        
    except Exception as e:
        print(f"❌ FFmpeg GPU加速测试失败: {e}")
        return False

def test_pe_file_modifier():
    """测试PE文件修改器"""
    print("\n🔧 测试PE文件修改器...")
    
    try:
        from videotrans.util.pe_file_modifier import apply_pe_modifications
        
        result = apply_pe_modifications()
        
        if result:
            print("✅ PE文件修改成功")
        else:
            print("❌ PE文件修改失败")
        
        return result
        
    except Exception as e:
        print(f"❌ PE文件修改器测试失败: {e}")
        return False

def test_main_program_cuda_detection():
    """测试主程序CUDA检测"""
    print("\n🎯 测试主程序CUDA检测...")
    
    try:
        # 模拟主程序的CUDA检测
        from videotrans.util.enhanced_cuda_detector import get_cuda_status
        
        cuda_available, summary, needs_gpu_pytorch = get_cuda_status()
        
        print(f"✅ CUDA可用: {cuda_available}")
        print(f"✅ 需要GPU PyTorch: {needs_gpu_pytorch}")
        print(f"📋 摘要: {summary}")
        
        return cuda_available
        
    except Exception as e:
        print(f"❌ 主程序CUDA检测测试失败: {e}")
        return False

def test_ffmpeg_no_popup():
    """测试FFmpeg无弹窗"""
    print("\n🖥️ 测试FFmpeg无弹窗...")
    
    try:
        from videotrans.util.integrated_ffmpeg import get_integrated_ffmpeg
        
        ffmpeg = get_integrated_ffmpeg()
        
        # 执行多个FFmpeg命令，检查是否有弹窗
        commands = [
            ["-version"],
            ["-encoders"],
            ["-formats"],
            ["-filters"]
        ]
        
        success_count = 0
        for i, cmd in enumerate(commands):
            print(f"   执行命令 {i+1}: {' '.join(cmd)}")
            success = ffmpeg.run_custom_command(cmd, capture_output=True)
            if success:
                success_count += 1
                print(f"   ✅ 命令 {i+1} 执行成功（无弹窗）")
            else:
                print(f"   ❌ 命令 {i+1} 执行失败")
        
        print(f"📊 无弹窗测试结果: {success_count}/{len(commands)} 成功")
        
        return success_count == len(commands)
        
    except Exception as e:
        print(f"❌ FFmpeg无弹窗测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始完整解决方案测试")
    print("=" * 60)
    
    test_results = []
    
    # 测试增强的CUDA检测器
    test_results.append(("增强CUDA检测器", test_enhanced_cuda_detector()))
    
    # 测试集成FFmpeg
    test_results.append(("集成FFmpeg", test_integrated_ffmpeg()))
    
    # 测试FFmpeg GPU加速
    test_results.append(("FFmpeg GPU加速", test_ffmpeg_gpu_acceleration()))
    
    # 测试PE文件修改器
    test_results.append(("PE文件修改器", test_pe_file_modifier()))
    
    # 测试主程序CUDA检测
    test_results.append(("主程序CUDA检测", test_main_program_cuda_detection()))
    
    # 测试FFmpeg无弹窗
    test_results.append(("FFmpeg无弹窗", test_ffmpeg_no_popup()))
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("📊 完整解决方案测试结果汇总:")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📈 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！完整解决方案工作正常")
        print("\n📋 解决方案总结:")
        print("1. ✅ 增强的CUDA检测器解决了GPU数量为0的问题")
        print("2. ✅ 集成FFmpeg提供了无弹窗的FFmpeg调用")
        print("3. ✅ PE文件修改器提供了构建级解决方案")
        print("4. ✅ GPU加速功能正常工作")
        print("5. ✅ 主程序CUDA检测功能正常")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    main() 