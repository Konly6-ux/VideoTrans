# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from videotrans.configure import config


class PathManager:
	"""集中路径管理：
	- 所有任务的临时文件统一放置在程序根目录下的 cache/task_<uuid>
	- 最终输出遵循 UI 选择的 user_output_dir（若为空则回退到 target_dir）
	- 不改变处理流程内部使用的文件命名，仅规范根路径与目录结构
	"""

	@staticmethod
	def get_cache_base() -> Path:
		base = Path(config.ROOT_DIR) / "cache"
		base.mkdir(parents=True, exist_ok=True)
		return base

	@staticmethod
	def make_task_cache(task_uuid: str) -> str:
		base = PathManager.get_cache_base()
		task_dir = base / f"{task_uuid}"
		task_dir.mkdir(parents=True, exist_ok=True)
		return task_dir.as_posix()

	@staticmethod
	def normalize_dir(path_str: Optional[str]) -> Optional[str]:
		if not path_str:
			return path_str
		p = Path(path_str).as_posix()
		return p.replace('//', '/')

	@staticmethod
	def ensure_task_dirs(cfg: Dict) -> None:
		"""确保任务关键目录存在且规范化。"""
		# 规范化用户输出目录
		user_output_dir = cfg.get('user_output_dir') or cfg.get('target_dir')
		if user_output_dir:
			user_output_dir = PathManager.normalize_dir(user_output_dir)
			cfg['user_output_dir'] = user_output_dir
			Path(user_output_dir).mkdir(parents=True, exist_ok=True)

		# 规范化目标目录
		if cfg.get('target_dir'):
			cfg['target_dir'] = PathManager.normalize_dir(cfg['target_dir'])
			Path(cfg['target_dir']).mkdir(parents=True, exist_ok=True)

		# 规范化并确保缓存目录
		if not cfg.get('cache_folder'):
			cfg['cache_folder'] = PathManager.make_task_cache(cfg.get('uuid') or cfg.get('id') or 'task')
		else:
			cfg['cache_folder'] = PathManager.normalize_dir(cfg['cache_folder'])
		Path(cfg['cache_folder']).mkdir(parents=True, exist_ok=True)

		# 常用派生路径（不改变原有命名，只保证在 cache 下）
		cfg['novoice_mp4'] = cfg.get('novoice_mp4') or f"{cfg['cache_folder']}/novoice.mp4"
		cfg['instrument'] = cfg.get('instrument') or f"{cfg['cache_folder']}/instrument.wav"
		cfg['vocal'] = cfg.get('vocal') or f"{cfg['cache_folder']}/vocal.wav"

	@staticmethod
	def get_batch_output_base(user_output_dir: str) -> str:
		"""批量模式下的统一输出根目录（用户输出目录/输出）。"""
		base = Path(user_output_dir) / "输出"
		base.mkdir(parents=True, exist_ok=True)
		return base.as_posix() 