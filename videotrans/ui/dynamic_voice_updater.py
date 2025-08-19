#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
动态角色更新器 - 让GUI实时获取最新的Edge TTS角色列表
"""

import asyncio
from typing import Dict, List
from PySide6.QtCore import QThread, Signal

from videotrans.configure import config
from videotrans.tts.edge_voice_manager import edge_voice_manager

class VoiceListUpdater(QThread):
    """角色列表更新线程"""
    
    voices_updated = Signal(dict)  # 角色更新完成信号
    update_progress = Signal(str)  # 更新进度信号
    
    def __init__(self):
        super().__init__()
        self.should_stop = False
    
    def run(self):
        """运行角色列表更新"""
        try:
            self.update_progress.emit("[SEARCH] 正在更新Edge TTS角色列表...")
            
            # 在新的事件循环中更新角色
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                success = loop.run_until_complete(edge_voice_manager.update_voices_cache())
                
                if success:
                    self.update_progress.emit("[OK] 角色列表更新成功")
                    
                    # 获取推荐的角色列表
                    recommended_voices = edge_voice_manager.get_recommended_voices()
                    
                    # 转换为GUI可用的格式
                    gui_voices = self.convert_to_gui_format(recommended_voices)
                    
                    self.voices_updated.emit(gui_voices)
                else:
                    self.update_progress.emit("[ERROR] 角色列表更新失败")
                    
            finally:
                loop.close()
                
        except Exception as e:
            config.logger.error(f"[ERROR] 角色列表更新出错: {e}")
            self.update_progress.emit(f"[ERROR] 更新出错: {str(e)}")
    
    def convert_to_gui_format(self, recommended_voices: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """转换为GUI可用的格式"""
        gui_format = {}
        
        # 语言映射
        lang_mapping = {
            'en-US': '英语',
            'ja-JP': '日语', 
            'ko-KR': '韩语',
            'zh-CN': '中文简',
            'fr-FR': '法语',
            'de-DE': '德语',
            'es-ES': '西班牙语', 
            'it-IT': '意大利语',
            'ru-RU': '俄语',
            'pt-BR': '葡萄牙语',
            'ar-SA': '阿拉伯语',
            'th-TH': '泰语',
            'vi-VN': '越南语',
            'hi-IN': '印地语'
        }
        
        for lang_code, voices in recommended_voices.items():
            display_name = lang_mapping.get(lang_code, lang_code)
            if voices:  # 只添加有角色的语言
                gui_format[display_name] = voices
        
        return gui_format
    
    def stop(self):
        """停止更新"""
        self.should_stop = True

def get_current_edge_voices() -> Dict[str, List[str]]:
    """获取当前可用的Edge TTS角色（同步版本）"""
    try:
        recommended_voices = edge_voice_manager.get_recommended_voices()
        
        if not recommended_voices:
            config.logger.warning("[WARN] 未找到缓存的角色，使用默认角色列表")
            return get_fallback_voices()
        
        # 转换为GUI格式
        updater = VoiceListUpdater()
        return updater.convert_to_gui_format(recommended_voices)
        
    except Exception as e:
        config.logger.error(f"[ERROR] 获取角色列表失败: {e}")
        return get_fallback_voices()

def get_fallback_voices() -> Dict[str, List[str]]:
    """获取备用角色列表"""
    return {
        "英语": [
            "en-US-AriaNeural", "en-US-JennyNeural", "en-US-GuyNeural",
            "en-US-AndrewNeural", "en-US-EmmaNeural", "en-US-BrianNeural"
        ],
        "日语": [
            # 女性角色 (8个)
            "ja-JP-NanamiNeural",      # 七海 (Neural)
            "ja-JP-AoiNeural",         # 碧衣 (Neural)
            "ja-JP-ShioriNeural",      # 志織 (Neural)
            "ja-JP-MayukiNeural",      # 真夕 (Neural)
            "ja-JP-AyumiNeural",       # 歩美 (Standard)
            "ja-JP-HarukaNeural",      # 春香 (Standard)
            "ja-JP-AyaNeural",         # 彩 (Neural)
            "ja-JP-MaiNeural",         # 舞 (Neural)
            # 男性角色 (5个)
            "ja-JP-KeitaNeural",       # 圭太 (Neural)
            "ja-JP-NaokiNeural",       # 直紀 (Neural)
            "ja-JP-DaichiNeural",      # 大智 (Neural)
            "ja-JP-IchiroNeural",      # 一郎 (Standard)
            "ja-JP-MasaruNeural"       # 将 (Neural)
        ],
        "韩语": [
            "ko-KR-SunHiNeural", "ko-KR-InJoonNeural", "ko-KR-BongJinNeural",
            "ko-KR-GookMinNeural", "ko-KR-JiMinNeural", "ko-KR-SeoHyeonNeural"
        ],
        "中文简": [
            "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunjianNeural",
            "zh-CN-XiaoyiNeural", "zh-CN-YunyangNeural", "zh-CN-XiaochenNeural"
        ],
        "法语": [
            "fr-FR-DeniseNeural", "fr-FR-HenriNeural", "fr-FR-AlainNeural",
            "fr-FR-BrigitteNeural", "fr-FR-CelesteNeural", "fr-FR-ClaudeNeural"
        ],
        "德语": [
            "de-DE-KatjaNeural", "de-DE-ConradNeural", "de-DE-AmalaNeural",
            "de-DE-BerndNeural", "de-DE-ChristelNeural", "de-DE-ElkeNeural"
        ],
        "西班牙语": [
            "es-ES-ElviraNeural", "es-ES-AlvaroNeural", "es-ES-AbrilNeural",
            "es-ES-ArnauNeural", "es-ES-DarioNeural", "es-ES-EliasNeural"
        ],
        "意大利语": [
            "it-IT-ElsaNeural", "it-IT-IsabellaNeural", "it-IT-DiegoNeural",
            "it-IT-BenignoNeural", "it-IT-CalimeroNeural", "it-IT-CataldoNeural"
        ],
        "俄语": [
            "ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural", "ru-RU-DariyaNeural",
            "ru-RU-AlekseiNeural", "ru-RU-AngelinaNeural", "ru-RU-AntonNeural"
        ],
        "葡萄牙语": [
            "pt-BR-FranciscaNeural", "pt-BR-AntonioNeural", "pt-BR-BrendaNeural",
            "pt-BR-DonatoNeural", "pt-BR-ElzaNeural", "pt-BR-FabioNeural"
        ]
    } 