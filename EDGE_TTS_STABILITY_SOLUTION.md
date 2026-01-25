# Edge TTS 稳定性问题完整解决方案

## 🚨 紧急通知（2026-01-21）

**Edge TTS 6.1.19 版本已失效！请立即更新到 7.2.7 版本**

---

## 快速修复

### 方法 1: 一键修复（推荐）

双击运行：
```
一键更新EdgeTTS到最新版本.bat
```

### 方法 2: Python 自动修复

```bash
python auto_fix_edge_tts.py
```

### 方法 3: 手动更新

```bash
pip install edge-tts==7.2.7 --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 版本更新历史

### ✅ 可用版本

| 版本 | 状态 | 测试日期 | 说明 |
|------|------|----------|------|
| **7.2.7** | ✅ 可用 | 2026-01-21 | 最新稳定版本，推荐使用 |
| **7.2.6** | ✅ 可用 | 2026-01-21 | 备用版本 |
| **7.2.5** | ✅ 可用 | 2026-01-21 | 备用版本 |

### ❌ 已失效版本

| 版本 | 状态 | 失效日期 | 错误信息 |
|------|------|----------|----------|
| **6.1.19** | ❌ 失效 | 2026-01-21 | 403 Forbidden |
| **6.1.18** | ❌ 失效 | 2026-01-21 | 403 Forbidden |
| **7.2.4** | ❌ 不稳定 | - | 间歇性失败 |
| **7.2.3** | ❌ 失效 | - | 403 Forbidden |
| **7.0.x** | ❌ 不稳定 | - | 多种错误 |

---

## 为什么 Edge TTS 会定期失效？

### 1. 根本原因

Edge TTS 是**非官方第三方库**，通过逆向工程 Microsoft Edge 浏览器的"大声朗读"功能实现：

1. **无官方 API**：Microsoft 未提供公开的 Edge TTS API
2. **依赖 WebSocket**：通过 WebSocket 连接到 Microsoft 语音服务
3. **认证机制变化**：Microsoft 定期更新认证 Token 和端点

### 2. 失效原因

| 原因 | 说明 | 频率 |
|------|------|------|
| **Token 过期** | WebSocket 认证 Token 定期更换 | 1-3 个月 |
| **端点变更** | 服务端点 URL 更新 | 不定期 |
| **协议更新** | WebSocket 通信协议调整 | 较少 |
| **限流机制** | 大量请求触发 IP 限流 | 使用量大时 |
| **库版本问题** | 新版本使用不稳定端点 | 版本更新时 |

### 3. 典型错误

```
403 Forbidden
Invalid response status
WSServerHandshakeError
Connection refused
Service unavailable
```

---

## 自动修复机制

### 1. 版本管理器

项目集成了 `edge_tts_version_manager.py`，提供：

- **自动检测**：检测当前版本是否可用
- **自动切换**：失效时自动切换到可用版本
- **版本测试**：测试多个版本找到可用的
- **配置缓存**：记录最后可用版本

### 2. 使用方法

```python
from videotrans.tts.edge_tts_version_manager import (
    ensure_edge_tts_available,
    quick_fix_edge_tts,
    get_edge_tts_status
)

# 确保可用
success, message = ensure_edge_tts_available()

# 快速修复
success, message = quick_fix_edge_tts()

# 获取状态
status = get_edge_tts_status()
```

### 3. 主程序集成

主程序启动时会自动检查 Edge TTS 版本：

```python
# sp.py 中的代码
from videotrans.tts.edge_tts_version_manager import ensure_edge_tts_available

edge_ok, edge_result = ensure_edge_tts_available()
if edge_ok:
    self.log(f"[OK] Edge TTS 版本 {edge_result} 可用")
else:
    self.log(f"[WARN] Edge TTS 不可用: {edge_result}")
```

---

## 长期解决方案

### 1. 定期检查更新

建议每月检查一次 Edge TTS 是否有新版本：

```bash
python -m pip index versions edge-tts
```

### 2. 监控错误日志

如果看到以下错误，说明需要更新：

```
403, message='Invalid response status'
WSServerHandshakeError
```

### 3. 备用 TTS 方案

建议配置备用 TTS 服务：

- **Google TTS**：免费，稳定性较好
- **Azure TTS**：官方服务，需要 API Key
- **本地 TTS**：完全离线，但效果一般

### 4. 云端配置（可选）

版本管理器支持从云端获取最新的可用版本列表：

```python
# 在 edge_tts_version_manager.py 中设置
CLOUD_CONFIG_URL = "https://your-server.com/edge_tts_config.json"
```

云端配置格式：
```json
{
  "stable_versions": ["7.2.7", "7.2.6", "7.2.5"],
  "broken_versions": ["6.1.19", "7.2.4", "7.2.3"],
  "recommended_version": "7.2.7",
  "update_time": "2026-01-21"
}
```

---

## 用户端修复指南

### 如果用户报告 Edge TTS 不可用

1. **立即通知用户更新**：
   ```
   请运行：一键更新EdgeTTS到最新版本.bat
   ```

2. **提供手动命令**：
   ```bash
   pip install edge-tts==7.2.7 --upgrade
   ```

3. **检查版本**：
   ```bash
   pip show edge-tts
   ```

4. **测试是否可用**：
   ```bash
   python test_edge_tts_now.py
   ```

### 如果更新后仍不可用

1. **检查网络连接**
2. **清除代理设置**
3. **尝试其他版本**（7.2.6, 7.2.5）
4. **切换到备用 TTS 服务**

---

## 技术细节

### Edge TTS 端点变化

| 版本范围 | 端点 | 状态 |
|----------|------|------|
| 7.2.7+ | 新端点（已修复） | ✅ 可用 |
| 7.0.0-7.2.4 | api.msedgeservices.com | ❌ 不稳定 |
| 6.x | speech.platform.bing.com | ❌ 已失效 |

### 认证机制

Edge TTS 使用以下认证参数：

```
TrustedClientToken: 固定 Token
Sec-MS-GEC: 动态生成的安全码
Sec-MS-GEC-Version: 浏览器版本号
ConnectionId: 随机 UUID
```

当 Microsoft 更新这些参数的生成逻辑时，旧版本就会失效。

---

## 总结

1. **Edge TTS 6.1.19 已失效**，必须更新到 7.2.7
2. **使用一键修复脚本**最简单
3. **版本管理器会自动处理**大部分问题
4. **定期检查更新**避免突然失效
5. **准备备用方案**确保服务连续性

---

## 相关文件

- `videotrans/tts/edge_tts_version_manager.py` - 版本管理器
- `一键更新EdgeTTS到最新版本.bat` - 一键修复脚本
- `auto_fix_edge_tts.py` - Python 自动修复脚本
- `test_edge_tts_now.py` - 测试脚本
- `requirements.txt` - 依赖配置

---

**最后更新：2026-01-21**
