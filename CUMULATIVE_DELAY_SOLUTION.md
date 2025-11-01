# 背景音累积延迟解决方案

## 问题描述
用户发现：**每次遇到背景音片段后，后面的字幕就会慢100ms**

## 根本原因
之前的实现只给所有字幕统一增加100ms延迟，但没有考虑背景音片段导致的时间轴偏移。

## 解决方案
**累积延迟策略**：每遇到一个背景音片段，就给后面所有字幕额外增加100ms延迟

### 延迟计算公式
```
总延迟 = 基础延迟(100ms) + (背景音数量 × 每个背景音延迟(100ms))
```

## 实现细节

### 1. 在生成timeline时记录背景音数量

```python
timeline = []
cursor = 0
background_count = 0  # 记录已经遇到的背景音片段数量

while i < len(audio_segments):
    seg = audio_segments[i]
    seg_type = seg.get('segment_type', '')
    
    if seg_type in ['tts_audio', 'tts_processed']:
        # TTS片段：生成字幕，记录当前背景音数量
        timeline.append({
            'start': start,
            'end': end,
            'text': seg_text,
            'background_count': background_count  # 记录此字幕前有多少个背景音
        })
    
    elif seg_type == 'background_audio':
        # 背景音：计数器+1
        background_count += 1
```

### 2. 生成SRT时应用累积延迟

```python
BASE_DELAY_MS = 100  # 基础延迟
PER_BACKGROUND_DELAY_MS = 100  # 每个背景音额外延迟

for idx, it in enumerate(timeline, start=1):
    # 计算累积延迟
    bg_count = it.get('background_count', 0)
    total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
    
    # 应用延迟
    delayed_start = it['start'] + total_delay
    delayed_end = it['end'] + total_delay
```

## 效果示例

### 场景：TTS1, 背景音1, TTS2, 背景音2, TTS3, TTS4

| 片段 | 前置背景音数 | 延迟计算 | 总延迟 |
|------|-------------|---------|--------|
| TTS1 | 0 | 100ms + 0×100ms | 100ms |
| 背景音1 | - | - | - |
| TTS2 | 1 | 100ms + 1×100ms | 200ms |
| 背景音2 | - | - | - |
| TTS3 | 2 | 100ms + 2×100ms | 300ms |
| TTS4 | 2 | 100ms + 2×100ms | 300ms |

### 时间轴对比

**修改前（统一100ms延迟）：**
```
TTS1: 0ms -> 100ms
背景音1: 2000ms - 5000ms
TTS2: 5000ms -> 5100ms  ❌ 慢了100ms
背景音2: 7000ms - 10000ms
TTS3: 10000ms -> 10100ms  ❌ 慢了200ms
TTS4: 12000ms -> 12100ms  ❌ 慢了200ms
```

**修改后（累积延迟）：**
```
TTS1: 0ms -> 100ms
背景音1: 2000ms - 5000ms
TTS2: 5000ms -> 5200ms  ✅ 补偿了背景音1的100ms
背景音2: 7000ms - 10000ms
TTS3: 10000ms -> 10300ms  ✅ 补偿了背景音1和2的200ms
TTS4: 12000ms -> 12300ms  ✅ 补偿了背景音1和2的200ms
```

## 应用范围

✅ **目标语言字幕**（如日语）
- 在 `_build_srt_from_final_segments` 方法中实现

✅ **源语言字幕**（如中文）
- 在 `_build_aligned_srts` 方法中实现

## 关键优势

1. **自动补偿背景音偏移**
   - 每个背景音片段导致的100ms偏移都会被自动补偿

2. **保持字幕与音频对齐**
   - 字幕始终与TTS音频保持同步

3. **适应任意数量的背景音**
   - 无论有多少个背景音片段，都能正确累积延迟

4. **简单直观的逻辑**
   - 延迟计算公式清晰易懂

## 测试验证

运行测试脚本验证功能：
```bash
python test_cumulative_delay_logic.py
```

## 相关文件

- `videotrans/task/_rate.py` - 主要实现文件
- `test_cumulative_delay_logic.py` - 测试脚本
