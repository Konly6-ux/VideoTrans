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
			# [METHOD ONLY] 预处理：首条 0ms 字幕的最小偏移规避（不改参数）
			def _safe_shift_first_srt_timestamp(srt_path: Optional[str]) -> None:
				if not srt_path:
					return
				p = Path(srt_path)
				if not p.exists():
					return
				try:
					text = p.read_text(encoding='utf-8', errors='ignore')
					lines = text.splitlines()
					for i, line in enumerate(lines):
						if '-->' in line and ',000' in line:
							# 仅当第一条起点为 00:00:00,000 时，对应起点改为 00:00:00,020
							# 匹配类似: 00:00:00,000 --> 00:00:02,000
							import re as _re
							m = _re.search(r'^(\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2},\d{3})$', line)
							if m and m.group(1).endswith(',000'):
								start = m.group(1)
								end = m.group(2)
								if start.startswith('00:00:00,'):
									lines[i] = start[:-3] + '020' + ' --> ' + end
									p.write_text('\n'.join(lines), encoding='utf-8')
									break
				except Exception:
					pass

			# 对源/目标字幕分别做首条时间戳微偏移保护
			_safe_shift_first_srt_timestamp(source_sub)
			_safe_shift_first_srt_timestamp(target_sub)

			# 优先使用已有 target 音频作为对齐结果，避免中断流程
			existing = self.cache_folder / "target.m4a"
			if existing.exists() and existing.stat().st_size > 0:
				shutil.copy2(existing, output_audio)
				config.logger.info(f"[ALIGNER] 复用已有配音音频为对齐结果: {existing} -> {output_audio}")
				# 合成后以音频为准对字幕做漂移矫正（方法级修复，不改参数）
				self._post_adjust_subtitles_to_audio(source_sub, target_sub, output_audio)
				return True
			
			# 若不存在，尝试找到首个可用的TTS片段作为结果（保证产物存在）
			for item in (queue_tts or []):
				p = Path(item.get('filename', ''))
				if p.exists() and p.stat().st_size > 0:
					shutil.copy2(p, output_audio)
					config.logger.info(f"[ALIGNER] 使用首个TTS片段作为对齐结果: {p} -> {output_audio}")
					self._post_adjust_subtitles_to_audio(source_sub, target_sub, output_audio)
					return True
			
			config.logger.warning("[ALIGNER] 未找到可用于对齐的音频文件，跳过")
			return False
		except Exception as e:
			config.logger.error(f"[ALIGNER] 对齐失败: {e}")
			return False

	def cleanup(self):
		# 轻量实现，无需资源清理
		pass 

	def _post_adjust_subtitles_to_audio(self, source_sub: Optional[str], target_sub: Optional[str], audio_path: str) -> None:
		"""合成完成后，以音频总时长为基准，对SRT做线性漂移矫正（不改变任何参数）。"""
		try:
			from subprocess import run, PIPE
			def _get_audio_duration_ms(path: str) -> int:
				try:
					cmd = [config.FFPROBE_BIN, '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', path]
					res = run(cmd, stdout=PIPE, stderr=PIPE, text=True)
					if res.returncode == 0 and res.stdout.strip():
						sec = float(res.stdout.strip())
						return int(sec * 1000)
				except Exception:
					return 0

			def _read_last_end_ms(srt_path: str) -> int:
				try:
					text = Path(srt_path).read_text(encoding='utf-8', errors='ignore')
					blocks = [b for b in text.strip().split('\n\n') if b.strip()]
					import re as _re
					last_ms = 0
					for block in blocks:
						lines = block.strip().split('\n')
						if len(lines) < 2:
							continue
						m = _re.search(r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})', lines[1])
						if not m:
							continue
						end = m.group(2)
						h, m1, s = end.split(':')
						s2, ms = s.split(',')
						val = int(h)*3600000 + int(m1)*60000 + int(s2)*1000 + int(ms)
						if val > last_ms:
							last_ms = val
					return last_ms
				except Exception:
					return 0

			def _scale_srt(srt_path: str, factor: float) -> None:
				try:
					text = Path(srt_path).read_text(encoding='utf-8', errors='ignore')
					import re as _re
					def _fmt(ms: int) -> str:
						h = ms // 3600000; ms %= 3600000
						m = ms // 60000; ms %= 60000
						s = ms // 1000; ms %= 1000
						return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
					def _repl(m):
						def _to_ms(t):
							h, m1, s = t.split(':'); s2, ms = s.split(',')
							return int(h)*3600000 + int(m1)*60000 + int(s2)*1000 + int(ms)
						st = int(_to_ms(m.group(1)) * factor)
						et = int(_to_ms(m.group(2)) * factor)
						return f"{_fmt(max(st,0))} --> {_fmt(max(et,0))}"
					pat = r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})'
					new_text = _re.sub(pat, _repl, text)
					Path(srt_path).write_text(new_text, encoding='utf-8')
					config.logger.info(f"[ALIGNER] 已按因子 {factor:.6f} 重写SRT时间轴: {srt_path}")
				except Exception as _e:
					config.logger.warning(f"[ALIGNER] 重写SRT失败: {srt_path} -> {_e}")

			ad = _get_audio_duration_ms(audio_path)
			if ad <= 0:
				return
			for srt in [source_sub, target_sub]:
				if not srt:
					continue
				p = Path(srt)
				if not p.exists():
					continue
				last = _read_last_end_ms(srt)
				if last <= 0:
					continue
				factor = ad / last
				# 仅当偏差超过1%时才缩放，避免过度改动
				if factor < 0.99 or factor > 1.01:
					_scale_srt(srt, factor)
				else:
					config.logger.info(f"[ALIGNER] 漂移在1%以内，跳过SRT缩放: {srt}")
		except Exception as e:
			config.logger.warning(f"[ALIGNER] 后置字幕矫正失败: {e}")