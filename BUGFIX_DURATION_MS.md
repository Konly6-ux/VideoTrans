# BugFix: duration_ms KeyError 修复

## 问题

```
2025-11-04 11:36:14,227 - Mimi定制版 - ERROR - [ERROR] 音频合并异常: 'duration_ms'
```

## 原因

在实现完美对齐方案时，我们将 `_process_audio_segment` 的返回值从 `duration_ms` 改为了 `actual_duration_ms`，但 `_merge_audio_segments` 函数中还在使用 `seg['duration_ms']`，导致 KeyError。

## 修复内容

### 修复1：_merge_audio_segments函数

**位置**：`videotrans/task/_rate.py` 第2813行

**修改前**：
```python
expected_duration_ms = seg.get('expected_duration', seg['duration_ms'])
```

**修改后**：
```python
expected_duration_ms = seg.get('expected_duration', seg.get('actual_duration_ms', actual_duration_ms))
```

**说明**：
- 使用 `seg.get('actual_duration_ms', actual_duration_ms)` 而不是 `seg['duration_ms']`
- 如果 `actual_duration_ms` 不存在，使用从文件获取的 `actual_duration_ms`
- 避免 KeyError

### 修复2：视频处理函数（背景音）

**位置**：`videotrans/task/_rate.py` 第2092行

**修改前**：
```python
'duration_ms': audio_segment.get('duration_ms', segment['duration_ms']),
```

**修改后**：
```python
'duration_ms': audio_segment.get('actual_duration_ms', segment['duration_ms']),
```

### 修复3：视频处理函数（TTS）

**位置**：`videotrans/task/_rate.py` 第2109行

**修改前**：
```python
target_duration_sec = audio_segment.get('duration_ms', segment['duration_ms']) / 1000.0
```

**修改后**：
```python
target_duration_sec = audio_segment.get('actual_duration_ms', segment['duration_ms']) / 1000.0
```

## 数据结构说明

### 输入（来自原始字幕）
```python
segment = {
    'text': '第一句话',
    'start_time_ms': 1000,  # 原始字幕时间
    'end_time_ms': 3500,    # 原始字幕时间
    'duration_ms': 2500,    # 预期时长
    'segment_type': 'tts_audio'
}
```

### 输出（音频处理后）
```python
audio_segment = {
    'text': '第一句话',
    'audio_file': 'tts1.mp3',
    'actual_duration_ms': 1750,  # 实际时长（关键！）
    'segment_type': 'tts_audio'
    # 注意：不包含start_time_ms和end_time_ms
}
```

### 时间轴计算后
```python
audio_segment = {
    'text': '第一句话',
    'audio_file': 'tts1.mp3',
    'actual_duration_ms': 1750,  # 实际时长
    'start_ms': 0,               # 计算的绝对时间
    'end_ms': 1750,              # 计算的绝对时间
    'segment_type': 'tts_audio'
}
```

## 关键点

1. **输入使用 `duration_ms`**：来自原始字幕的预期时长
2. **输出使用 `actual_duration_ms`**：实际生成的音频时长
3. **合并使用 `actual_duration_ms`**：确保使用实际时长
4. **字幕使用 `start_ms` 和 `end_ms`**：计算好的绝对时间

## 验证

运行验证脚本：
```bash
python verify_duration_ms_fix.py
```

预期输出：
```
✅ 所有检查通过！
```

## 完整流程

```
步骤1: 解析原始字幕
└─ segment['duration_ms'] = 2500ms (预期时长)

步骤2: 识别间隔和背景音
└─ segment['duration_ms'] = 100ms (预期时长)

步骤3: 处理音频片段
├─ 输入: segment['duration_ms'] (预期时长)
└─ 输出: audio_segment['actual_duration_ms'] (实际时长)

步骤3.5: 计算绝对时间轴
├─ 输入: audio_segment['actual_duration_ms']
└─ 输出: audio_segment['start_ms'], audio_segment['end_ms']

步骤5: 合并音频
├─ 使用: audio_segment['actual_duration_ms']
└─ 避免: audio_segment['duration_ms'] (不存在，会导致KeyError)

步骤6: 生成字幕
├─ 使用: audio_segment['start_ms'], audio_segment['end_ms']
└─ 结果: 字幕时间 = 音频时间
```

## 总结

这个修复确保了：
1. ✅ 不会出现 KeyError
2. ✅ 使用实际音频时长而非预期时长
3. ✅ 字幕与音频完美对齐

现在可以重新测试，应该不会再出现 `'duration_ms'` 错误了！
