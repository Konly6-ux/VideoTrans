#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版 - 洗稿管理模块
智能文本优化和改写功能
"""

import os
import json
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Any, Callable
from dataclasses import dataclass, asdict
from enum import Enum

# ==================== 数据类型定义 ====================
class RewriteType(Enum):
    """洗稿类型"""
    TRANSLATION = "translation"      # 翻译优化
    STYLE_IMPROVE = "style_improve"  # 风格改进
    GRAMMAR_FIX = "grammar_fix"      # 语法修正
    SIMPLIFY = "simplify"            # 简化表达
    FORMAL = "formal"                # 正式化
    CASUAL = "casual"                # 口语化

@dataclass
class PromptTemplate:
    """提示词模板"""
    id: str
    name: str
    content: str
    type: RewriteType
    created_time: datetime
    usage_count: int = 0
    
    def to_dict(self):
        """转换为字典"""
        data = asdict(self)
        data['created_time'] = self.created_time.isoformat()
        data['type'] = self.type.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict):
        """从字典创建"""
        data['created_time'] = datetime.fromisoformat(data['created_time'])
        data['type'] = RewriteType(data['type'])
        return cls(**data)

@dataclass
class RewriteHistory:
    """洗稿历史记录"""
    id: str
    original_text: str
    result_text: str
    prompt_used: str
    model_used: str
    temperature: float
    created_time: datetime
    processing_time: float
    
    def to_dict(self):
        """转换为字典"""
        data = asdict(self)
        data['created_time'] = self.created_time.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict):
        """从字典创建"""
        data['created_time'] = datetime.fromisoformat(data['created_time'])
        return cls(**data)

# ==================== 提示词管理器 ====================
class PromptManager:
    """提示词管理器"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        self.prompts_file = self.config_dir / "rewrite_prompts.json"
        self.prompts: Dict[str, PromptTemplate] = {}
        self.load_prompts()
        self.init_default_prompts()
    
    def init_default_prompts(self):
        """初始化默认提示词"""
        default_prompts = [
            {
                "id": "translate_natural",
                "name": "自然翻译",
                "content": "请将以下内容翻译成自然流畅的中文，保持原文的意思和语气：",
                "type": RewriteType.TRANSLATION
            },
            {
                "id": "style_improve",
                "name": "风格改进",
                "content": "请优化以下文本的表达风格，使其更加生动有趣：",
                "type": RewriteType.STYLE_IMPROVE
            },
            {
                "id": "grammar_fix",
                "name": "语法修正",
                "content": "请修正以下文本中的语法错误，使其更加规范：",
                "type": RewriteType.GRAMMAR_FIX
            },
            {
                "id": "simplify",
                "name": "简化表达",
                "content": "请简化以下文本的表达，使其更加通俗易懂：",
                "type": RewriteType.SIMPLIFY
            },
            {
                "id": "formal",
                "name": "正式化",
                "content": "请将以下文本改写为正式的表达方式：",
                "type": RewriteType.FORMAL
            },
            {
                "id": "casual",
                "name": "口语化",
                "content": "请将以下文本改写为口语化的表达方式：",
                "type": RewriteType.CASUAL
            }
        ]
        
        for prompt_data in default_prompts:
            if prompt_data["id"] not in self.prompts:
                prompt = PromptTemplate(
                    id=prompt_data["id"],
                    name=prompt_data["name"],
                    content=prompt_data["content"],
                    type=prompt_data["type"],
                    created_time=datetime.now()
                )
                self.prompts[prompt_data["id"]] = prompt
        
        self.save_prompts()
    
    def load_prompts(self):
        """加载提示词"""
        if self.prompts_file.exists():
            try:
                with open(self.prompts_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for prompt_data in data:
                        prompt = PromptTemplate.from_dict(prompt_data)
                        self.prompts[prompt.id] = prompt
            except Exception as e:
                print(f"加载提示词失败: {e}")
    
    def save_prompts(self):
        """保存提示词"""
        try:
            data = [prompt.to_dict() for prompt in self.prompts.values()]
            with open(self.prompts_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存提示词失败: {e}")
    
    def add_prompt(self, name: str, content: str, prompt_type: RewriteType) -> str:
        """添加提示词"""
        prompt_id = f"custom_{int(time.time())}"
        prompt = PromptTemplate(
            id=prompt_id,
            name=name,
            content=content,
            type=prompt_type,
            created_time=datetime.now()
        )
        self.prompts[prompt_id] = prompt
        self.save_prompts()
        return prompt_id
    
    def update_prompt(self, prompt_id: str, name: str, content: str, prompt_type: RewriteType):
        """更新提示词"""
        if prompt_id in self.prompts:
            prompt = self.prompts[prompt_id]
            prompt.name = name
            prompt.content = content
            prompt.type = prompt_type
            self.save_prompts()
    
    def delete_prompt(self, prompt_id: str):
        """删除提示词"""
        if prompt_id in self.prompts and not prompt_id.startswith("default_"):
            del self.prompts[prompt_id]
            self.save_prompts()
    
    def get_prompt(self, prompt_id: str) -> Optional[PromptTemplate]:
        """获取提示词"""
        return self.prompts.get(prompt_id)
    
    def get_all_prompts(self) -> List[PromptTemplate]:
        """获取所有提示词"""
        return list(self.prompts.values())
    
    def get_prompts_by_type(self, prompt_type: RewriteType) -> List[PromptTemplate]:
        """根据类型获取提示词"""
        return [p for p in self.prompts.values() if p.type == prompt_type]
    
    def increment_usage(self, prompt_id: str):
        """增加使用次数"""
        if prompt_id in self.prompts:
            self.prompts[prompt_id].usage_count += 1
            self.save_prompts()

# ==================== AI洗稿引擎 ====================
class AIRewriteEngine:
    """AI洗稿引擎"""
    
    def __init__(self):
        self.available_models = {
            "GPT-3.5": self._gpt_rewrite,
            "GPT-4": self._gpt_rewrite,
            "Claude": self._claude_rewrite,
            "本地模型": self._local_rewrite
        }
    
    def rewrite_text(self, text: str, prompt: str, model: str, temperature: float = 0.7) -> str:
        """洗稿文本"""
        if model not in self.available_models:
            raise ValueError(f"不支持的模型: {model}")
        
        return self.available_models[model](text, prompt, temperature)
    
    def _gpt_rewrite(self, text: str, prompt: str, temperature: float) -> str:
        """GPT模型洗稿"""
        try:
            import openai
            # 这里需要配置OpenAI API密钥
            # openai.api_key = "your-api-key"
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo" if "GPT-3.5" in prompt else "gpt-4",
                messages=[
                    {"role": "system", "content": "你是一个专业的文本优化助手。"},
                    {"role": "user", "content": f"{prompt}\n\n{text}"}
                ],
                temperature=temperature,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except ImportError:
            return f"[模拟GPT响应] 优化后的文本: {text[:100]}..."
        except Exception as e:
            return f"[GPT错误] {str(e)}"
    
    def _claude_rewrite(self, text: str, prompt: str, temperature: float) -> str:
        """Claude模型洗稿"""
        try:
            import anthropic
            # 这里需要配置Claude API密钥
            # client = anthropic.Anthropic(api_key="your-api-key")
            
            # response = client.messages.create(
            #     model="claude-3-sonnet-20240229",
            #     max_tokens=2000,
            #     temperature=temperature,
            #     messages=[{"role": "user", "content": f"{prompt}\n\n{text}"}]
            # )
            # return response.content[0].text
            
            return f"[模拟Claude响应] 优化后的文本: {text[:100]}..."
        except ImportError:
            return f"[模拟Claude响应] 优化后的文本: {text[:100]}..."
        except Exception as e:
            return f"[Claude错误] {str(e)}"
    
    def _local_rewrite(self, text: str, prompt: str, temperature: float) -> str:
        """本地模型洗稿"""
        # 这里可以集成本地的大语言模型
        return f"[本地模型响应] 优化后的文本: {text[:100]}..."

# ==================== 历史记录管理器 ====================
class HistoryManager:
    """历史记录管理器"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        self.history_file = self.config_dir / "rewrite_history.json"
        self.history: List[RewriteHistory] = []
        self.load_history()
    
    def load_history(self):
        """加载历史记录"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.history = [RewriteHistory.from_dict(item) for item in data]
            except Exception as e:
                print(f"加载历史记录失败: {e}")
    
    def save_history(self):
        """保存历史记录"""
        try:
            data = [item.to_dict() for item in self.history]
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")
    
    def add_history(self, original_text: str, result_text: str, prompt_used: str, 
                   model_used: str, temperature: float, processing_time: float):
        """添加历史记录"""
        history_item = RewriteHistory(
            id=f"rewrite_{int(time.time())}",
            original_text=original_text,
            result_text=result_text,
            prompt_used=prompt_used,
            model_used=model_used,
            temperature=temperature,
            created_time=datetime.now(),
            processing_time=processing_time
        )
        self.history.append(history_item)
        
        # 限制历史记录数量
        if len(self.history) > 1000:
            self.history = self.history[-1000:]
        
        self.save_history()
    
    def get_history(self, limit: int = 50) -> List[RewriteHistory]:
        """获取历史记录"""
        return self.history[-limit:] if limit > 0 else self.history
    
    def clear_history(self):
        """清空历史记录"""
        self.history.clear()
        self.save_history()
    
    def delete_history(self, history_id: str):
        """删除指定历史记录"""
        self.history = [h for h in self.history if h.id != history_id]
        self.save_history()

# ==================== 文件处理器 ====================
class FileProcessor:
    """文件处理器"""
    
    def __init__(self):
        self.supported_formats = ['.txt', '.md', '.srt', '.ass', '.vtt']
    
    def load_text_from_file(self, file_path: str) -> str:
        """从文件加载文本"""
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        if file_path.suffix.lower() not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {file_path.suffix}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # 尝试其他编码
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
    
    def save_text_to_file(self, text: str, file_path: str):
        """保存文本到文件"""
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(text)
    
    def export_history_to_file(self, history_items: List[RewriteHistory], file_path: str):
        """导出历史记录到文件"""
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("Mimi定制版 - 洗稿历史记录\n")
            f.write("=" * 50 + "\n\n")
            
            for item in history_items:
                f.write(f"时间: {item.created_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"模型: {item.model_used}\n")
                f.write(f"处理时间: {item.processing_time:.2f}秒\n")
                f.write(f"提示词: {item.prompt_used}\n")
                f.write(f"原文:\n{item.original_text}\n")
                f.write(f"结果:\n{item.result_text}\n")
                f.write("-" * 50 + "\n\n")

# ==================== 洗稿管理器主类 ====================
class RewriteManager:
    """洗稿管理器主类"""
    
    def __init__(self, config_dir: str = "config"):
        self.prompt_manager = PromptManager(config_dir)
        self.history_manager = HistoryManager(config_dir)
        self.ai_engine = AIRewriteEngine()
        self.file_processor = FileProcessor()
        self.progress_callback: Optional[Callable[[int], None]] = None
    
    def set_progress_callback(self, callback: Callable[[int], None]):
        """设置进度回调"""
        self.progress_callback = callback
    
    def rewrite_text(self, text: str, prompt_id: str, model: str, temperature: float = 0.7) -> str:
        """洗稿文本"""
        if not text.strip():
            return ""
        
        # 获取提示词
        prompt_template = self.prompt_manager.get_prompt(prompt_id)
        if not prompt_template:
            raise ValueError(f"提示词不存在: {prompt_id}")
        
        # 更新使用次数
        self.prompt_manager.increment_usage(prompt_id)
        
        # 记录开始时间
        start_time = time.time()
        
        # 更新进度
        if self.progress_callback:
            self.progress_callback(10)
        
        try:
            # 执行洗稿
            result = self.ai_engine.rewrite_text(
                text, prompt_template.content, model, temperature
            )
            
            # 更新进度
            if self.progress_callback:
                self.progress_callback(90)
            
            # 计算处理时间
            processing_time = time.time() - start_time
            
            # 保存历史记录
            self.history_manager.add_history(
                text, result, prompt_template.content, model, temperature, processing_time
            )
            
            # 完成
            if self.progress_callback:
                self.progress_callback(100)
            
            return result
            
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(0)
            raise e
    
    def get_prompts(self) -> List[PromptTemplate]:
        """获取所有提示词"""
        return self.prompt_manager.get_all_prompts()
    
    def add_prompt(self, name: str, content: str, prompt_type: RewriteType) -> str:
        """添加提示词"""
        return self.prompt_manager.add_prompt(name, content, prompt_type)
    
    def update_prompt(self, prompt_id: str, name: str, content: str, prompt_type: RewriteType):
        """更新提示词"""
        self.prompt_manager.update_prompt(prompt_id, name, content, prompt_type)
    
    def delete_prompt(self, prompt_id: str):
        """删除提示词"""
        self.prompt_manager.delete_prompt(prompt_id)
    
    def get_history(self, limit: int = 50) -> List[RewriteHistory]:
        """获取历史记录"""
        return self.history_manager.get_history(limit)
    
    def clear_history(self):
        """清空历史记录"""
        self.history_manager.clear_history()
    
    def delete_history(self, history_id: str):
        """删除历史记录"""
        self.history_manager.delete_history(history_id)
    
    def load_text_from_file(self, file_path: str) -> str:
        """从文件加载文本"""
        return self.file_processor.load_text_from_file(file_path)
    
    def save_text_to_file(self, text: str, file_path: str):
        """保存文本到文件"""
        self.file_processor.save_text_to_file(text, file_path)
    
    def export_history(self, file_path: str, limit: int = 100):
        """导出历史记录"""
        history = self.history_manager.get_history(limit)
        self.file_processor.export_history_to_file(history, file_path)

# ==================== 导出 ====================
__all__ = [
    'RewriteManager', 'PromptManager', 'HistoryManager', 'AIRewriteEngine',
    'PromptTemplate', 'RewriteHistory', 'RewriteType'
] 