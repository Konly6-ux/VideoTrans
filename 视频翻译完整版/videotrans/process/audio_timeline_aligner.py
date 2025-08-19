# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path
from typing import List, Dict, Optional

from videotrans.configure import config


class AudioTimelineAligner:
	"""
	时间轴对齐器（轻量占位实现）
	- 首选：直接复用已生成的 target 音频（cache_folder/target.m4a）
	- 可扩展：未来在此实现基于 queue_tts 的精确拼接/拉伸
	"""

	def __init__(self, cache_folder: str):
		self.cache_folder = Path(cache_folder)
		self.cache_folder.mkdir(parents=True, exist_ok=True)

	def align_audio_to_subtitle_timeline(
		self,
		queue_tts: List[Dict],
		source_sub: Optional[str],
		target_sub: Optional[str],
		output_audio: str,
	) -> bool:
		try:
			# 优先使用已有 target 音频作为对齐结果，避免中断流程
			existing = self.cache_folder / "target.m4a"
			if existing.exists() and existing.stat().st_size > 0:
				shutil.copy2(existing, output_audio)
				config.logger.info(f"[ALIGNER] 复用已有配音音频为对齐结果: {existing} -> {output_audio}")
				return True
			
			# 若不存在，尝试找到首个可用的TTS片段作为结果（保证产物存在）
			for item in (queue_tts or []):
				p = Path(item.get('filename', ''))
				if p.exists() and p.stat().st_size > 0:
					shutil.copy2(p, output_audio)
					config.logger.info(f"[ALIGNER] 使用首个TTS片段作为对齐结果: {p} -> {output_audio}")
					return True
			
			config.logger.warning("[ALIGNER] 未找到可用于对齐的音频文件，跳过")
			return False
		except Exception as e:
			config.logger.error(f"[ALIGNER] 对齐失败: {e}")
			return False

	def cleanup(self):
		# 轻量实现，无需资源清理
		pass 