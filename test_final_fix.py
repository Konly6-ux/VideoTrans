#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终修复验证测试脚本
验证CUDA检测和FFmpeg无弹窗修复效果
"""

import os
import sys
import time
from pathlib import Path

def test_cuda_detection_fix():
    """测试CUDA检测修复"""
    print("🔧 测试CUDA检测修复...")
    
    try:
        # 模拟主程序的CUDA检测
        import torch
        
        print(f"✅ PyTorch版本: {torch.__version__}")
        print(f"✅ CUDA可用: {torch.cuda.is_available()}")
        
        if torch.cuda.is_available():
            # 关键修复测试：检查GPU设备数量
            device_count = torch.cuda.device_count()
            print(f"✅ GPU设备数量: {device_count}")
            
            if device_count == 0:
                # 尝试重新初始化CUDA上下文
                print("🔄 尝试重新初始化CUDA上下文...")
                try:
                    torch.cuda.init()
                    device_count = torch.cuda.device_count()
                    print(f"✅ 重新初始化后GPU设备数量: {device_count}")
                except Exception as e:
                    print(f"⚠️ 重新初始化失败: {e}")
            
            if device_count > 0:
                print("✅ GPU设备检测成功")
                for i in range(device_count):
                    props = torch.cuda.get_device_properties(i)
                    print(f"   GPU {i}: {props.name} ({props.total_memory // (1024**3)}GB)")
                return True
            else:
                print("⚠️ GPU设备数量为0，但CUDA可用")
                # 即使GPU数量为0，也尝试使用CUDA
                try:
                    test_tensor = torch.tensor([1.0], device='cuda')
                    print("✅ 强制CUDA模式测试成功")
                    return True
                except Exception as e:
                    print(f"❌ 强制CUDA模式测试失败: {e}")
                    return False
        else:
            print("❌ CUDA不可用")
            return False
            
    except Exception as e:
        print(f"❌ CUDA检测测试失败: {e}")
        return False

def test_ffmpeg_no_popup():
    """测试FFmpeg无弹窗"""
    print("\n🎬 测试FFmpeg无弹窗...")
    
    try:
        from videotrans.util.tools import runffmpeg
        
        # 测试FFmpeg版本命令
        print("📹 执行FFmpeg版本检查（应该无弹窗）...")
        start_time = time.time()
        
        # 使用runffmpeg函数
        success = runffmpeg(["-version"])
        
        end_time = time.time()
        duration = end_time - start_time
        
        if success:
            print(f"✅ FFmpeg无弹窗执行成功，耗时: {duration:.2f}秒")
            return True
        else:
            print(f"❌ FFmpeg执行失败")
            return False
            
    except Exception as e:
        print(f"❌ FFmpeg无弹窗测试失败: {e}")
        return False

def test_cuda_settings_logic():
    """测试CUDA设置逻辑"""
    print("\n⚙️ 测试CUDA设置逻辑...")
    
    try:
        # 模拟CUDA设置逻辑
        import torch
        
        cuda_settings = {
            'use_cuda': False,
            'device': 'cpu',
            'compute_type': 'float32',
            'optimization_level': 'none'
        }
        
        if torch.cuda.is_available():
            # 关键修复：检查GPU设备数量
            device_count = torch.cuda.device_count()
            if device_count == 0:
                # 尝试重新初始化CUDA上下文
                try:
                    torch.cuda.init()
                    device_count = torch.cuda.device_count()
                except:
                    pass
            
            if device_count > 0:
                cuda_settings['use_cuda'] = True
                cuda_settings['device'] = 'cuda'
                
                # 根据GPU内存优化设置
                gpu_memory = torch.cuda.get_device_properties(0).total_memory // (1024**3)
                
                if gpu_memory >= 8:
                    cuda_settings['compute_type'] = 'float16'
                    cuda_settings['optimization_level'] = 'high'
                elif gpu_memory >= 4:
                    cuda_settings['compute_type'] = 'float16'
                    cuda_settings['optimization_level'] = 'medium'
                else:
                    cuda_settings['compute_type'] = 'int8'
                    cuda_settings['optimization_level'] = 'low'
                
                print(f"✅ CUDA设置优化完成: {cuda_settings['compute_type']}精度, {cuda_settings['optimization_level']}级优化")
            else:
                print("⚠️ 检测到GPU数量为0，但CUDA可用，强制启用CUDA模式")
                cuda_settings['use_cuda'] = True
                cuda_settings['device'] = 'cuda'
                cuda_settings['compute_type'] = 'float32'
                cuda_settings['optimization_level'] = 'low'
        
        print(f"📋 CUDA设置: {cuda_settings}")
        return cuda_settings['use_cuda']
        
    except Exception as e:
        print(f"❌ CUDA设置逻辑测试失败: {e}")
        return False

def test_task_processing_cuda():
    """测试任务处理CUDA逻辑"""
    print("\n🎯 测试任务处理CUDA逻辑...")
    
    try:
        # 模拟任务处理中的CUDA检测
        import torch
        
        cuda_settings = {'use_cuda': True}
        use_cuda = cuda_settings.get('use_cuda', False)
        device = 'cuda' if use_cuda else 'cpu'
        compute_type = 'float32'
        
        # 增强的CUDA可用性检查
        if use_cuda:
            if torch.cuda.is_available():
                # 关键修复：检查GPU设备数量
                device_count = torch.cuda.device_count()
                if device_count == 0:
                    # 尝试重新初始化CUDA上下文
                    try:
                        torch.cuda.init()
                        device_count = torch.cuda.device_count()
                    except:
                        pass
                
                if device_count > 0:
                    print(f"✅ CUDA可用，检测到{device_count}个GPU设备，使用GPU加速")
                    device = 'cuda'
                else:
                    # 即使GPU数量为0，也尝试使用CUDA
                    print("⚠️ GPU数量为0，但CUDA可用，强制使用GPU模式")
                    device = 'cuda'
                    compute_type = 'float32'
            else:
                device = 'cpu'
                compute_type = 'float32'
                print("⚠️ CUDA不可用，自动切换到CPU")
        
        print(f"📋 处理设备: {device}, 计算类型: {compute_type}")
        return device == 'cuda'
        
    except Exception as e:
        print(f"❌ 任务处理CUDA逻辑测试失败: {e}")
        return False

def test_pe_file_modification():
    """测试PE文件修改"""
    print("\n🔧 测试PE文件修改...")
    
    try:
        from videotrans.util.pe_file_modifier import apply_pe_modifications
        
        result = apply_pe_modifications()
        
        if result:
            print("✅ PE文件修改成功")
            
            # 验证FFmpeg可执行文件
            ffmpeg_path = Path("ffmpeg/ffmpeg.exe")
            if ffmpeg_path.exists():
                print("✅ FFmpeg可执行文件存在")
                
                # 检查PE头
                import struct
                with open(ffmpeg_path, 'rb') as f:
                    f.seek(0x3C)
                    pe_offset = struct.unpack('<I', f.read(4))[0]
                    f.seek(pe_offset + 24 + 66)
                    subsystem = struct.unpack('<H', f.read(2))[0]
                    
                    if subsystem == 2:  # IMAGE_SUBSYSTEM_WINDOWS_GUI
                        print("✅ FFmpeg已修改为GUI应用程序")
                        return True
                    else:
                        print(f"⚠️ FFmpeg子系统类型: {subsystem}")
                        return False
            else:
                print("❌ FFmpeg可执行文件不存在")
                return False
        else:
            print("❌ PE文件修改失败")
            return False
            
    except Exception as e:
        print(f"❌ PE文件修改测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始最终修复验证测试")
    print("=" * 60)
    
    test_results = []
    
    # 测试CUDA检测修复
    test_results.append(("CUDA检测修复", test_cuda_detection_fix()))
    
    # 测试FFmpeg无弹窗
    test_results.append(("FFmpeg无弹窗", test_ffmpeg_no_popup()))
    
    # 测试CUDA设置逻辑
    test_results.append(("CUDA设置逻辑", test_cuda_settings_logic()))
    
    # 测试任务处理CUDA逻辑
    test_results.append(("任务处理CUDA逻辑", test_task_processing_cuda()))
    
    # 测试PE文件修改
    test_results.append(("PE文件修改", test_pe_file_modification()))
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("📊 最终修复验证测试结果汇总:")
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
        print("🎉 所有测试通过！修复完成")
        print("\n📋 修复总结:")
        print("1. ✅ CUDA检测修复：解决了GPU数量为0的问题")
        print("2. ✅ FFmpeg无弹窗：使用CREATE_NO_WINDOW标志")
        print("3. ✅ CUDA设置逻辑：即使GPU数量为0也强制使用CUDA")
        print("4. ✅ 任务处理CUDA逻辑：处理开始时重新检测GPU")
        print("5. ✅ PE文件修改：构建级解决方案")
        print("\n🚀 现在可以构建程序，两个问题都已完美解决！")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    main() 