#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证duration_ms修复
"""

from pathlib import Path

def verify_fix():
    """验证duration_ms已经正确替换为actual_duration_ms"""
    
    print("=" * 70)
    print("验证duration_ms修复")
    print("=" * 70)
    
    rate_file = Path("videotrans/task/_rate.py")
    content = rate_file.read_text(encoding='utf-8')
    
    # 检查1：_merge_audio_segments使用actual_duration_ms
    print("\n[检查1] 验证_merge_audio_segments使用actual_duration_ms...")
    if "seg.get('expected_duration', seg.get('actual_duration_ms'" in content:
        print("✅ 通过：_merge_audio_segments使用actual_duration_ms")
    else:
        print("❌ 失败：_merge_audio_segments仍使用duration_ms")
        return False
    
    # 检查2：视频处理使用actual_duration_ms
    print("\n[检查2] 验证视频处理使用actual_duration_ms...")
    if "audio_segment.get('actual_duration_ms', segment['duration_ms'])" in content:
        print("✅ 通过：视频处理使用actual_duration_ms")
    else:
        print("❌ 失败：视频处理仍使用duration_ms")
        return False
    
    # 检查3：确保没有直接访问seg['duration_ms']导致KeyError
    print("\n[检查3] 检查可能导致KeyError的代码...")
    
    # 查找_merge_audio_segments函数
    merge_audio_start = content.find("def _merge_audio_segments")
    if merge_audio_start > 0:
        merge_audio_end = content.find("\n    def ", merge_audio_start + 1)
        merge_audio_content = content[merge_audio_start:merge_audio_end]
        
        # 检查是否有seg['duration_ms']
        if "seg['duration_ms']" in merge_audio_content:
            print("❌ 失败：_merge_audio_segments中仍有seg['duration_ms']")
            return False
        else:
            print("✅ 通过：_merge_audio_segments中没有seg['duration_ms']")
    
    print("\n" + "=" * 70)
    print("✅ 所有检查通过！")
    print("=" * 70)
    
    print("\n修复总结：")
    print("1. ✅ _merge_audio_segments使用actual_duration_ms")
    print("2. ✅ 视频处理使用actual_duration_ms")
    print("3. ✅ 没有直接访问seg['duration_ms']导致KeyError")
    
    print("\n说明：")
    print("- segment['duration_ms']：来自原始字幕的预期时长（输入）")
    print("- actual_duration_ms：实际生成的音频时长（输出）")
    print("- 合并时使用actual_duration_ms，确保使用实际时长")
    
    return True

if __name__ == "__main__":
    try:
        import sys
        success = verify_fix()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 验证过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
