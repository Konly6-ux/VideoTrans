# 🚨 Edge TTS 紧急更新通知

## 重要通知

**发布日期：2026年1月21日**

Edge TTS 6.1.19 版本已失效，所有用户必须立即更新到 7.2.7 版本。

---

## 问题表现

如果您看到以下错误信息，说明需要更新：

```
403, message='Invalid response status'
Edge TTS服务暂时不可用
WSServerHandshakeError
```

---

## 解决方法

### 方法一：一键修复（最简单）

1. 找到软件目录中的文件：`一键更新EdgeTTS到最新版本.bat`
2. 双击运行
3. 等待更新完成
4. 重启软件

### 方法二：手动更新

打开命令提示符（CMD），运行以下命令：

```bash
pip install edge-tts==7.2.7 --upgrade
```

### 方法三：使用 Python 脚本

运行软件目录中的：
```bash
python auto_fix_edge_tts.py
```

---

## 验证更新

更新完成后，运行以下命令验证：

```bash
pip show edge-tts
```

应该显示：
```
Name: edge-tts
Version: 7.2.7
```

---

## 常见问题

### Q1: 为什么会突然不可用？

A: Edge TTS 是非官方服务，Microsoft 会定期更新其认证机制，导致旧版本失效。

### Q2: 以后还会失效吗？

A: 可能会。建议定期检查更新，或使用软件内置的自动更新功能。

### Q3: 更新后仍然不可用怎么办？

A: 请尝试：
1. 检查网络连接
2. 重启软件
3. 联系技术支持

### Q4: 可以使用其他 TTS 服务吗？

A: 可以。软件支持多种 TTS 服务：
- Google TTS
- Azure TTS
- 其他在线 TTS 服务

---

## 技术支持

如有问题，请联系技术支持。

---

**重要提醒：请尽快更新，避免影响正常使用！**
