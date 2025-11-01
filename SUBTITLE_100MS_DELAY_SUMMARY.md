# 字幕100ms延迟功能实现总结

## 需求说明
用户要求：**所有字幕条目的开始和结束时间都整体延后100ms**

## 实现位置
`videotrans/task/_rate.py` 文件中的两个字幕生成方法：

### 1. `_build_srt_from_final_segments` - 目标语言字幕
在生成SRT文件时，给每个条目的开始和结束时间都加上100ms

### 2. `_build_aligned_srts` - 源语言字幕
同样在生成SRT文件时，给每个条目的开始和结束时间都加上100ms

## 代码实现

```python
# 生成SRT文件
def ms_to_srt(ms: int) -> str:
    ms = max(0, int(ms))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

# [USER-REQUEST] 所有字幕时间轴整体延后100ms
SUBTITLE_DELAY_MS = 100

lines = []
for idx, it in enumerate(timeline, start=1):
    # 开始和结束时间都增加100ms
    delayed_start = it['start'] + SUBTITLE_DELAY_MS
    delayed_end = it['end'] + SUBTITLE_DELAY_MS
    
    start_str = ms_to_srt(delayed_start)
    end_str = ms_to_srt(delayed_end)
    text = it['text'] if it['text'] is not None else ''
    
    lines.append(f"{idx}")
    lines.append(f"{start_str} --> {end_str}")
    lines.append(text)
    lines.append("")
```

## 效果说明

### 修改前
```
1
00:00:00,000 --> 00:00:02,000
第一句话

2
00:00:02,100 --> 00:00:04,500
第二句话

3
00:00:04,600 --> 00:00:07,200
第三句话
```

### 修改后
```
1
00:00:00,100 --> 00:00:02,100
第一句话

2
00:00:02,200 --> 00:00:04,600
第二句话

3
00:00:04,700 --> 00:00:07,300
第三句话
```

## 关键特性

✅ **每条字幕都延后100ms**
- 不仅仅是第一条，而是所有字幕条目

✅ **开始和结束时间都延后**
- 保持字幕时长不变
- 保持字幕之间的间隔不变

✅ **应用于所有字幕**
- 目标语言字幕（如日语）
- 源语言字幕（如中文）

## 实际效果

1. **字幕出现时间稍晚**
   - 给观众反应时间
   - 避免字幕过早出现

2. **时长和间隔保持不变**
   - 只是整体平移100ms
   - 不影响字幕的相对位置关系

3. **与音频对齐**
   - 字幕仍然与TTS音频对齐
   - 只是稍微延后显示

## 测试验证
运行 `test_subtitle_delay_100ms.py` 验证功能正确性

## 相关文件
- `videotrans/task/_rate.py` - 主要实现文件
- `test_subtitle_delay_100ms.py` - 测试脚本
