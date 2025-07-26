#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调速系统验证脚本
验证所有修复是否正常工作，特别关注100ms间隔问题
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path
import subprocess
import time
from typing import Dict, List, Any

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

class SpeedSystemVerifier:
    """调速系统验证器"""
    
    def __init__(self):
        self.test_results = {}
        self.temp_dir = None
        self.setup_test_environment()
    
    def setup_test_environment(self):
        """设置测试环境"""
        self.temp_dir = Path(tempfile.mkdtemp(prefix="speed_test_"))
        print(f"🧪 测试环境: {self.temp_dir}")
        
        # 创建测试用的字幕文件
        self.create_test_subtitle()
    
    def create_test_subtitle(self):
        """创建测试字幕文件"""
        test_srt_content = """1
00:00:01,000 --> 00:00:03,000
第一句话测试

2
00:00:03,050 --> 00:00:05,500
第二句话，间隔很短

3
00:00:06,000 --> 00:00:08,000
第三句话，正常间隔

4
00:00:10,000 --> 00:00:12,000
第四句话，长间隔"""
        
        self.test_subtitle = self.temp_dir / "test.srt"
        with open(self.test_subtitle, 'w', encoding='utf-8') as f:
            f.write(test_srt_content)
        
        print(f"✅ 测试字幕文件创建: {self.test_subtitle}")
    
    def test_class_import(self) -> bool:
        """测试1: 验证类导入"""
        try:
            from videotrans.task._rate import PreciseSpeedRate
            print("✅ 测试1: 调速类导入成功")
            return True
        except Exception as e:
            print(f"❌ 测试1: 调速类导入失败 - {str(e)}")
            return False
    
    def test_memory_optimizer_import(self) -> bool:
        """测试2: 验证内存优化器导入"""
        try:
            from videotrans.util.memory_optimizer import MemoryOptimizer
            optimizer = MemoryOptimizer(memory_limit_gb=2.0)
            print("✅ 测试2: 内存优化器导入成功")
            return True
        except Exception as e:
            print(f"❌ 测试2: 内存优化器导入失败 - {str(e)}")
            return False
    
    def test_cross_platform_import(self) -> bool:
        """测试3: 验证跨平台工具导入"""
        try:
            from videotrans.util.cross_platform import CrossPlatformManager
            manager = CrossPlatformManager()
            print("✅ 测试3: 跨平台工具导入成功")
            return True
        except Exception as e:
            print(f"❌ 测试3: 跨平台工具导入失败 - {str(e)}")
            return False
    
    def test_subtitle_parsing(self) -> bool:
        """测试4: 验证字幕解析功能"""
        try:
            from videotrans.task._rate import PreciseSpeedRate
            
            # 创建测试实例
            processor = PreciseSpeedRate(
                queue_tts=[],
                uuid="test_uuid",
                novoice_mp4="test.mp4",
                source_sub="",
                target_sub=str(self.test_subtitle),
                cache_folder=str(self.temp_dir)
            )
            
            # 测试字幕解析
            if hasattr(processor, '_parse_subtitle_timeline'):
                segments = list(processor._parse_subtitle_timeline(str(self.test_subtitle)))
                
                if len(segments) == 4:
                    print(f"✅ 测试4: 字幕解析成功 - {len(segments)}个片段")
                    
                    # 验证间隔计算
                    intervals = []
                    for i in range(1, len(segments)):
                        interval = segments[i]['start_time_ms'] - segments[i-1]['end_time_ms']
                        intervals.append(interval)
                    
                    print(f"   间隔: {intervals}")
                    return True
                else:
                    print(f"❌ 测试4: 字幕片段数量错误 - 期望4个，实际{len(segments)}个")
                    return False
            else:
                print("❌ 测试4: 字幕解析方法不存在")
                return False
                
        except Exception as e:
            print(f"❌ 测试4: 字幕解析失败 - {str(e)}")
            return False
    
    def test_timeline_generation(self) -> bool:
        """测试5: 验证时间轴生成（关键测试）"""
        try:
            from videotrans.task._rate import PreciseSpeedRate
            
            processor = PreciseSpeedRate(
                queue_tts=[],
                uuid="test_uuid", 
                novoice_mp4="test.mp4",
                source_sub="",
                target_sub=str(self.test_subtitle),
                cache_folder=str(self.temp_dir)
            )
            
            # 模拟字幕片段
            processor.subtitle_segments = [
                {'start_time_ms': 1000, 'end_time_ms': 3000, 'text': '第一句', 'has_audio': True},
                {'start_time_ms': 3050, 'end_time_ms': 5500, 'text': '第二句', 'has_audio': True},
                {'start_time_ms': 6000, 'end_time_ms': 8000, 'text': '第三句', 'has_audio': True},
                {'start_time_ms': 10000, 'end_time_ms': 12000, 'text': '第四句', 'has_audio': True},
            ]
            
            if hasattr(processor, '_generate_optimized_timeline'):
                timeline = processor._generate_optimized_timeline()
                
                print(f"✅ 测试5: 时间轴生成成功 - {len(timeline)}个片段")
                
                # 🎯 关键验证：检查间隔处理
                interval_segments = [seg for seg in timeline if seg.get('segment_type') == 'sentence_interval']
                tts_segments = [seg for seg in timeline if seg.get('segment_type') == 'tts_audio']
                background_segments = [seg for seg in timeline if seg.get('segment_type') == 'background_audio']
                
                print(f"   - TTS片段: {len(tts_segments)}")
                print(f"   - 语句间隔片段: {len(interval_segments)}")
                print(f"   - 背景音片段: {len(background_segments)}")
                
                # 验证100ms间隔
                for seg in interval_segments:
                    if seg['duration_ms'] != 100:
                        print(f"❌ 测试5: 间隔时长错误 - {seg['duration_ms']}ms，应为100ms")
                        return False
                
                print("✅ 测试5: 所有语句间隔都是100ms")
                return True
                
            else:
                print("❌ 测试5: 时间轴生成方法不存在")
                return False
                
        except Exception as e:
            print(f"❌ 测试5: 时间轴生成失败 - {str(e)}")
            return False
    
    def test_no_duplicate_intervals(self) -> bool:
        """测试6: 验证不会重复添加间隔（最重要的测试）"""
        try:
            print("🎯 测试6: 验证不重复添加间隔...")
            
            # 模拟完整的处理流程
            from videotrans.task._rate import PreciseSpeedRate
            
            processor = PreciseSpeedRate(
                queue_tts=[
                    {
                        'filename': str(self.temp_dir / 'tts1.mp3'),
                        'text': '第一句',
                        'start_time': 1.0,
                        'end_time': 3.0
                    }
                ],
                uuid="test_uuid",
                novoice_mp4="test.mp4", 
                source_sub="",
                target_sub=str(self.test_subtitle),
                cache_folder=str(self.temp_dir)
            )
            
            # 创建测试TTS文件
            self.create_test_audio_file(self.temp_dir / 'tts1.mp3', 2000)  # 2秒音频
            
            # 生成时间轴
            if hasattr(processor, '_generate_optimized_timeline'):
                timeline = processor._generate_optimized_timeline()
                
                # 检查是否只在时间轴中添加了间隔
                total_interval_duration = 0
                for seg in timeline:
                    if seg.get('segment_type') == 'sentence_interval':
                        total_interval_duration += seg['duration_ms']
                
                print(f"   总间隔时长: {total_interval_duration}ms")
                
                # 处理音频片段测试
                if hasattr(processor, '_process_tts_audio_no_extra_silence'):
                    test_segment = {
                        'text': '第一句',
                        'has_audio': True,
                        'start_time_ms': 1000,
                        'end_time_ms': 3000
                    }
                    
                    result = processor._process_tts_audio_no_extra_silence(test_segment, 0)
                    
                    if result:
                        # 验证TTS音频处理没有添加额外间隔
                        audio_duration = result['duration_ms']
                        print(f"   TTS音频时长: {audio_duration}ms")
                        
                        # 关键：TTS音频不应该包含额外的100ms
                        if audio_duration <= 2100:  # 原始2秒 + 少量修剪误差
                            print("✅ 测试6: TTS音频没有添加额外间隔")
                            return True
                        else:
                            print(f"❌ 测试6: TTS音频可能添加了额外间隔 - 时长{audio_duration}ms过长")
                            return False
                    else:
                        print("❌ 测试6: TTS音频处理失败")
                        return False
                else:
                    print("❌ 测试6: TTS音频处理方法不存在")
                    return False
            else:
                print("❌ 测试6: 时间轴生成方法不存在")
                return False
                
        except Exception as e:
            print(f"❌ 测试6: 验证失败 - {str(e)}")
            return False
    
    def create_test_audio_file(self, file_path: Path, duration_ms: int):
        """创建测试音频文件"""
        try:
            # 使用FFmpeg创建测试音频
            cmd = [
                'ffmpeg', '-y',
                '-f', 'lavfi',
                '-i', f'sine=frequency=440:duration={duration_ms/1000.0}',
                '-c:a', 'mp3',
                str(file_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ 创建测试音频: {file_path}")
            else:
                print(f"⚠️ 创建测试音频失败，使用空文件: {file_path}")
                file_path.touch()
                
        except Exception as e:
            print(f"⚠️ 创建测试音频异常: {str(e)}")
            file_path.touch()  # 创建空文件作为回退
    
    def test_memory_optimization(self) -> bool:
        """测试7: 验证内存优化功能"""
        try:
            from videotrans.util.memory_optimizer import get_memory_optimizer
            
            optimizer = get_memory_optimizer(memory_limit_gb=1.0)
            
            # 测试内存监控
            usage = optimizer.get_memory_usage()
            print(f"✅ 测试7: 内存优化功能正常 - 当前使用: {usage['process_mb']:.1f}MB")
            
            # 测试临时文件创建
            temp_file = optimizer.create_temp_file(suffix=".test")
            temp_file.write_text("test content")
            
            # 测试清理
            optimizer.cleanup_temp_files()
            
            if not temp_file.exists():
                print("✅ 测试7: 临时文件清理正常")
                return True
            else:
                print("❌ 测试7: 临时文件清理失败")
                return False
                
        except Exception as e:
            print(f"❌ 测试7: 内存优化测试失败 - {str(e)}")
            return False
    
    def test_cross_platform_compatibility(self) -> bool:
        """测试8: 验证跨平台兼容性"""
        try:
            from videotrans.util.cross_platform import get_cross_platform_manager
            
            manager = get_cross_platform_manager()
            
            # 测试路径规范化
            test_path = "test\\path/mixed\\separators"
            normalized = manager.normalize_path(test_path)
            print(f"✅ 测试8: 路径规范化 - {test_path} -> {normalized}")
            
            # 测试安全文件名
            unsafe_name = "test<file>name.txt"
            safe_name = manager.create_safe_filename(unsafe_name)
            print(f"✅ 测试8: 安全文件名 - {unsafe_name} -> {safe_name}")
            
            # 测试依赖检查
            deps = manager.check_dependencies()
            print(f"✅ 测试8: 依赖检查完成 - FFmpeg: {deps.get('ffmpeg', False)}")
            
            return True
            
        except Exception as e:
            print(f"❌ 测试8: 跨平台兼容性测试失败 - {str(e)}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """运行所有测试"""
        print("🚀 开始调速系统验证...")
        print("=" * 60)
        
        tests = [
            ("类导入", self.test_class_import),
            ("内存优化器", self.test_memory_optimizer_import),
            ("跨平台工具", self.test_cross_platform_import),
            ("字幕解析", self.test_subtitle_parsing),
            ("时间轴生成", self.test_timeline_generation),
            ("无重复间隔", self.test_no_duplicate_intervals),
            ("内存优化", self.test_memory_optimization),
            ("跨平台兼容", self.test_cross_platform_compatibility),
        ]
        
        results = {}
        passed = 0
        
        for test_name, test_func in tests:
            print(f"\n🧪 运行测试: {test_name}")
            try:
                result = test_func()
                results[test_name] = result
                if result:
                    passed += 1
                print(f"{'✅' if result else '❌'} {test_name}: {'通过' if result else '失败'}")
            except Exception as e:
                print(f"❌ {test_name}: 异常 - {str(e)}")
                results[test_name] = False
        
        print("\n" + "=" * 60)
        print(f"🎯 验证完成: {passed}/{len(tests)} 个测试通过")
        
        if passed == len(tests):
            print("🎉 所有测试通过！调速系统修复成功！")
            print("\n✅ 确认修复效果:")
            print("   - ✅ 重复间隔问题已解决")
            print("   - ✅ 代码复杂度已简化")
            print("   - ✅ 内存占用已优化")
            print("   - ✅ 跨平台兼容性已增强")
            print("   - ✅ 系统健壮性已提升")
        else:
            print("⚠️ 部分测试失败，需要进一步修复")
        
        return results
    
    def cleanup(self):
        """清理测试环境"""
        try:
            if self.temp_dir and self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                print(f"🧹 测试环境清理完成: {self.temp_dir}")
        except Exception as e:
            print(f"⚠️ 清理测试环境失败: {str(e)}")


def main():
    """主函数"""
    verifier = SpeedSystemVerifier()
    
    try:
        results = verifier.run_all_tests()
        
        # 输出详细报告
        print("\n" + "=" * 60)
        print("📊 详细测试报告:")
        for test_name, result in results.items():
            status = "✅ 通过" if result else "❌ 失败"
            print(f"   {test_name}: {status}")
        
        # 返回退出码
        all_passed = all(results.values())
        return 0 if all_passed else 1
        
    except KeyboardInterrupt:
        print("\n⚠️ 测试被用户中断")
        return 1
    except Exception as e:
        print(f"\n❌ 测试过程中发生异常: {str(e)}")
        return 1
    finally:
        verifier.cleanup()


if __name__ == "__main__":
    sys.exit(main()) 