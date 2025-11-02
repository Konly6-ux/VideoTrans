# 第一句字幕对齐功能

## 问题描述
第一句字幕的时间轴必须与源字幕完全一致，否则后面所有字幕都会错位。

## 解决方案
自动读取源字幕第一句话的开始时间，并计算偏移量，使生成的字幕第一句话与源字幕完全对齐。

## 实现逻辑

### 1. 读取源字幕第一句话的时间
```python
# 在 _build_aligned_srts 方法中
first_subtitle_start_ms = None
if source_srt_path and Path(source_srt_path).exists():
    content = Path(source_srt_path).read_text(encoding='utf-8')
    blocks = [b for b in content.split('\n\n') if b.strip()]
    if blocks:
        first_block = blocks[0]
        lines = first_block.strip().split('\n')
        if len(lines) >= 2 and ' --> ' in lines[1]:
            start_str = lines[1].split(' --> ')[0].strip()
            first_subtitle_start_ms = self._srt_time_to_ms(start_str)
```

### 2. 计算对齐偏移量
```python
# 在 _build_srt_from_final_segments 方法中
first_subtitle_offset = 0
if first_subtitle_start_ms is not None and timeline:
    # 第一句话原本的开始时间（应用延迟后）
    first_original_start = timeline[0]['start']
    first_bg_count = timeline[0].get('background_count', 0)
    first_calculated_delay = BASE_DELAY_MS + (first_bg_count * PER_BACKGROUND_DELAY_MS)
    first_would_be_start = first_original_start + first_calculated_delay
    
    # 计算需要的偏移量
    first_subtitle_offset = first_subtitle_start_ms - first_would_be_start
```

### 3. 应用偏移量到所有字幕
```python
for idx, it in enumerate(timeline, start=1):
    bg_count = it.get('background_count', 0)
    total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
    
    # 所有字幕都应用相同的偏移量
    delayed_start = it['start'] + total_delay + first_subtitle_offset
    delayed_end = it['end'] + total_delay + first_subtitle_offset
```

## 效果示例

### 场景：源字幕第一句从700ms开始

**修改前：**
```
原本计算：第一句会在 100ms 开始（基础延迟）
实际需要：第一句应在 700ms 开始（源字幕时间）
结果：不对齐，差了 600ms
```

**修改后：**
```
1. 读取源字幕：第一句在 700ms
2. 计算偏移：700ms - 100ms = 600ms
3. 应用偏移：所有字幕都增加 600ms
4. 结果：
   - 第一句：100ms + 600ms = 700ms ✅ 完美对齐
   - 第二句：1043ms + 600ms = 1643ms
   - 第三句：2606ms + 600ms = 3206ms
   - ...所有字幕都正确对齐
```

## 日志输出示例

```
[FIRST-SUBTITLE] 源字幕第一句开始时间: 700ms (00:00:00,700)
[FIRST-SUBTITLE] 将第一句话对齐到源字幕时间: 700ms
[FIRST-SUBTITLE] 第一句话偏移量: 600ms
[FIRST-SUBTITLE] 原本会在 100ms，现在对齐到 700ms

[SUBTITLE-DELAY] 条目1: 0ms -> 700ms (基础100ms + 背景音0×200ms + 对齐偏移600ms = 总延迟700ms)
[SUBTITLE-DELAY] 条目2: 943ms -> 1643ms (基础100ms + 背景音0×200ms + 对齐偏移600ms = 总延迟700ms)
```

## 关键优势

1. **自动对齐**
   - 无需手动调整
   - 自动读取源字幕时间

2. **全局一致**
   - 所有字幕应用相同偏移量
   - 保持字幕之间的相对位置

3. **完美同步**
   - 第一句话与源字幕完全一致
   - 后续字幕自动跟随对齐

4. **兼容性好**
   - 如果没有源字幕，偏移量为0
   - 不影响原有逻辑

## 测试验证

运行视频处理任务后，检查：
1. 日志中的 `[FIRST-SUBTITLE]` 信息
2. 生成的字幕第一句话的时间
3. 与源字幕对比，确认完全一致

## 相关文件
- `videotrans/task/_rate.py` - 主要实现文件
  - `_build_aligned_srts` 方法：读取源字幕第一句时间
  - `_build_srt_from_final_segments` 方法：计算并应用偏移量
