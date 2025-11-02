#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证完整回滚 - 确保所有first_subtitle相关代码都已移除
"""

def verify_rollback():
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("验证完整回滚")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否还有相关代码
    issues = []
    
    if 'first_subtitle_start_ms' in content:
        issues.append("❌ 仍然存在 first_subtitle_start_ms 引用")
    else:
        print("✅ 已移除所有 first_subtitle_start_ms 引用")
    
    if 'first_subtitle_offset' in content:
        issues.append("❌ 仍然存在 first_subtitle_offset 引用")
    else:
        print("✅ 已移除所有 first_subtitle_offset 引用")
    
    # 检查方法签名
    if 'def _build_srt_from_final_segments(self, audio_segments: List[Dict[str, Any]], target_srt_path: str) -> bool:' in content:
        print("✅ 方法签名正确（无first_subtitle_start_ms参数）")
    else:
        issues.append("❌ 方法签名不正确")
    
    # 检查调用
    if 'ok_target = self._build_srt_from_final_segments(audio_segments, target_srt_path)' in content:
        print("✅ 方法调用正确（无first_subtitle_start_ms参数）")
    else:
        issues.append("❌ 方法调用不正确")
    
    print("\n" + "=" * 60)
    if issues:
        print("❌ 回滚不完整，发现以下问题：")
        for issue in issues:
            print(f"  {issue}")
        return False
    else:
        print("✅ 回滚完整！所有first_subtitle相关代码已移除")
        print("\n保留的功能：")
        print("  - 基础100ms延迟")
        print("  - 每个背景音额外200ms延迟")
        print("  - 背景音累积延迟逻辑")
        print("  - 开头间隔音修复（不添加<2秒的间隔音）")
        return True

if __name__ == "__main__":
    verify_rollback()
