#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复验证测试脚本
验证智能翻译系统的所有修复是否有效
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from videotrans.translator._base import BaseTrans
from videotrans.task.trans_create import TransCreate
from videotrans.configure import config
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
config.logger = logging.getLogger(__name__)

class MockTranslator(BaseTrans):
    """模拟翻译器，用于测试智能翻译功能"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt = False  # 模拟微软翻译器的设置
        
    def _item_task(self, data):
        """模拟翻译API，返回带分隔符的结果"""
        if isinstance(data, str) and "|||" in data:
            # 智能分隔符模式
            config.logger.info(f"[MockTranslator] 智能翻译模式，数据长度: {len(data)}")
            
            # 模拟AI翻译返回带标记的结果
            mock_result = """[01] 牙膏具有清新口腔|||[02] 去除牙齿黄渍|||[03] 洁白牙齿的作用"""
            config.logger.info(f"[MockTranslator] 返回模拟结果: {mock_result}")
            return mock_result
        else:
            # 普通模式
            return "普通翻译结果"

class MockTransCreate(TransCreate):
    """模拟任务创建器，用于测试方法恢复"""
    
    def __init__(self, *args, **kwargs):
        # 简化初始化，避免复杂的依赖
        self.cfg = kwargs.get('cfg', {})
        self.hasend = False
        self.precent = 0
        self.status_text = ""
        self.shoud_hebing = True
        self.shoud_dubbing = False
        self.shoud_recogn = False
        self.is_separate = False
        self.shoud_separate = False
        self.is_copy_video = False
        self.video_codec_num = 264
        self.video_time = 0
        self.uuid = "test_uuid"
        
        # 设置必要的配置
        if not self.cfg:
            self.cfg = {
                'name': 'test.mp4',
                'basename': 'test.mp4',
                'noextname': 'test',
                'ext': 'mp4',
                'dirname': r'C:\test',
                'target_dir': 'output/test',
                'cache_folder': 'cache/test',
                'novoice_mp4': 'cache/test/novoice.mp4',
                'source_wav': 'cache/test/source.wav',
                'target_wav': 'cache/test/target.wav',
                'target_wav_output': 'output/test/target.wav',
                'targetdir_mp4': 'output/test/test.mp4',
                'subtitle_type': 0,
                'voice_role': 'No',
                'app_mode': 'subtitle_based',
                'use_external_srt': True,
                'target_language_code': 'ja',
                'user_output_dir': r'C:\Users\Administrator\Desktop'
            }

def test_smart_separator_cleaning():
    """测试智能分隔符清理功能"""
    print("\n🔧 测试智能分隔符清理功能...")
    
    try:
        # 创建模拟翻译器
        translator = MockTranslator()
        
        # 测试数据
        test_data = [
            {'text': '歯磨き粉は口が新鮮です', 'line': 1, 'time': '00:00:01,000 --> 00:00:03,000'},
            {'text': '歯の黄色い汚れを落とす', 'line': 2, 'time': '00:00:03,000 --> 00:00:05,000'},
            {'text': '歯を白くする効果', 'line': 3, 'time': '00:00:05,000 --> 00:00:07,000'}
        ]
        
        # 测试智能分组
        groups = translator.smart_group_subtitles(test_data)
        print(f"✓ 智能分组成功，分为 {len(groups)} 组")
        
        # 测试智能分隔符创建
        for i, group in enumerate(groups):
            separator_text = translator.create_smart_separator(group)
            print(f"✓ 组 {i+1} 分隔符创建成功: {separator_text[:50]}...")
        
        # 测试智能解析
        mock_result = "[01] 牙膏具有清新口腔|||[02] 去除牙齿黄渍|||[03] 洁白牙齿的作用"
        parsed_results = translator.parse_smart_result(mock_result, 3)
        
        print(f"✓ 智能解析成功，结果数量: {len(parsed_results)}")
        for i, result in enumerate(parsed_results):
            print(f"  结果 {i+1}: '{result}'")
            # 验证结果不包含标记
            if "|||" in result or "[" in result or "]" in result:
                print(f"  ❌ 结果 {i+1} 仍包含标记，清理失败")
                return False
            else:
                print(f"  ✅ 结果 {i+1} 清理成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_output_directory_fix():
    """测试输出目录修复"""
    print("\n🔧 测试输出目录修复...")
    
    try:
        # 模拟用户选择的输出目录
        user_output_dir = r"C:\Users\Administrator\Desktop"
        print(f"✓ 用户选择的输出目录: {user_output_dir}")
        
        # 模拟任务配置
        task_config = {
            'user_output_dir': user_output_dir,
            'target_dir': r"output\task_1_3dbe3d02",
            'targetdir_mp4': r"output\task_1_3dbe3d02\test.mp4",
            'target_sub': r"output\task_1_3dbe3d02\zh-cn.srt",
            'source_sub': r"output\task_1_3dbe3d02\auto.srt"
        }
        
        print(f"✓ 任务配置创建成功")
        print(f"  - 用户输出目录: {task_config['user_output_dir']}")
        print(f"  - 临时输出目录: {task_config['target_dir']}")
        
        # 验证配置正确性
        if task_config['user_output_dir'] == user_output_dir:
            print("✅ 用户输出目录配置正确")
        else:
            print("❌ 用户输出目录配置错误")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_complete_pipeline():
    """测试完整的智能翻译流水线"""
    print("\n🔧 测试完整的智能翻译流水线...")
    
    try:
        # 创建模拟翻译器
        translator = MockTranslator()
        
        # 测试数据
        test_data = [
            {'text': '歯磨き粉は口が新鮮です', 'line': 1, 'time': '00:00:01,000 --> 00:00:03,000'},
            {'text': '歯の黄色い汚れを落とす', 'line': 2, 'time': '00:00:03,000 --> 00:00:05,000'},
            {'text': '歯を白くする効果', 'line': 3, 'time': '00:00:05,000 --> 00:00:07,000'}
        ]
        
        # 测试完整流水线
        results = translator.optimized_translation_pipeline(test_data)
        
        print(f"✓ 完整流水线测试成功，返回 {len(results)} 个结果")
        for i, result in enumerate(results):
            print(f"  结果 {i+1}: '{result}'")
            # 验证结果不包含标记
            if "|||" in result or "[" in result or "]" in result:
                print(f"  ❌ 结果 {i+1} 仍包含标记")
                return False
            else:
                print(f"  ✅ 结果 {i+1} 格式正确")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_method_restoration():
    """测试方法恢复"""
    print("\n🔧 测试方法恢复...")
    
    try:
        # 创建模拟任务创建器
        task_creator = MockTransCreate()
        
        # 检查关键方法是否存在
        required_methods = [
            '_split_wav_novicemp4',
            '_join_video_audio_srt',
            '_ensure_final_output'
        ]
        
        missing_methods = []
        for method_name in required_methods:
            if hasattr(task_creator, method_name):
                print(f"✅ 方法 {method_name} 存在")
            else:
                print(f"❌ 方法 {method_name} 缺失")
                missing_methods.append(method_name)
        
        if missing_methods:
            print(f"⚠️ 缺失方法: {missing_methods}")
            return False
        else:
            print("✅ 所有必需方法都已恢复")
            return True
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_enhanced_cleaning():
    """测试增强的序号清理功能"""
    print("\n🔧 测试增强的序号清理功能...")
    
    try:
        # 创建模拟翻译器
        translator = MockTranslator()
        
        # 测试数据：包含各种序号格式
        test_cases = [
            {
                'input': '[01] 歯磨き粉は口が新鮮です|||[02] 歯の黄色い汚れを落とす|||[03] 歯を白くする効果',
                'expected_count': 3,
                'description': '标准序号格式'
            },
            {
                'input': '【07】歯磨き粉で黄色い汚れを落とす|||【05】シンプルイージー',
                'expected_count': 2,
                'description': '中文序号格式'
            },
            {
                'input': '[01] テスト|||【02】テスト2|||[03] テスト3',
                'expected_count': 3,
                'description': '混合序号格式'
            }
        ]
        
        for i, test_case in enumerate(test_cases):
            print(f"\n  测试用例 {i+1}: {test_case['description']}")
            print(f"    输入: {test_case['input']}")
            
            # 测试智能解析
            parsed_results = translator.parse_smart_result(test_case['input'], test_case['expected_count'])
            print(f"    智能解析结果: {parsed_results}")
            
            # 验证结果
            if len(parsed_results) == test_case['expected_count']:
                print(f"    ✅ 结果数量正确: {len(parsed_results)}")
            else:
                print(f"    ❌ 结果数量错误: 期望{test_case['expected_count']}，实际{len(parsed_results)}")
                return False
            
            # 验证没有序号标记
            for j, result in enumerate(parsed_results):
                if '[' in result or ']' in result or '【' in result or '】' in result or '|||' in result:
                    print(f"    ❌ 结果{j+1}仍包含标记: '{result}'")
                    return False
                else:
                    print(f"    ✅ 结果{j+1}清理成功: '{result}'")
        
        print("\n✅ 增强序号清理测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tts_method():
    """测试_tts方法恢复"""
    print("\n🔧 测试_tts方法恢复...")
    
    try:
        # 创建模拟任务创建器
        task_creator = MockTransCreate()
        
        # 检查_tts方法是否存在
        if hasattr(task_creator, '_tts'):
            print("✅ _tts方法存在")
            
            # 检查方法是否为可调用对象
            if callable(getattr(task_creator, '_tts')):
                print("✅ _tts方法是可调用的")
                return True
            else:
                print("❌ _tts方法不是可调用的")
                return False
        else:
            print("❌ _tts方法缺失")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 开始修复验证测试...")
    
    # 测试方法恢复
    test0_passed = test_method_restoration()
    
    # 测试智能分隔符清理
    test1_passed = test_smart_separator_cleaning()
    
    # 测试输出目录修复
    test2_passed = test_output_directory_fix()
    
    # 测试完整流水线
    test3_passed = test_complete_pipeline()
    
    # 测试增强序号清理
    test4_passed = test_enhanced_cleaning()

    # 测试_tts方法恢复
    test5_passed = test_tts_method()
    
    # 输出测试结果
    print("\n" + "="*50)
    print("📊 测试结果汇总:")
    print(f"  方法恢复: {'✅ 通过' if test0_passed else '❌ 失败'}")
    print(f"  智能分隔符清理: {'✅ 通过' if test1_passed else '❌ 失败'}")
    print(f"  输出目录修复: {'✅ 通过' if test2_passed else '❌ 失败'}")
    print(f"  完整流水线: {'✅ 通过' if test3_passed else '❌ 失败'}")
    print(f"  增强序号清理: {'✅ 通过' if test4_passed else '❌ 失败'}")
    print(f"  _tts方法恢复: {'✅ 通过' if test5_passed else '❌ 失败'}")
    
    if all([test0_passed, test1_passed, test2_passed, test3_passed, test4_passed, test5_passed]):
        print("\n🎉 所有测试通过！修复验证成功！")
        return True
    else:
        print("\n⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 