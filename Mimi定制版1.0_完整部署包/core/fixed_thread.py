class MultiTaskProcessingThread(QThread):
    """多任务处理线程 - 处理视频转换任务"""
    
    # 定义信号
    progress_updated = Signal(str)
    task_finished = Signal(str, bool, str)
    all_finished = Signal(bool, str)
    
    def __init__(self, tasks, output_dir, settings):
        """初始化处理线程
        
        Args:
            tasks: 任务列表，每个任务是一个字典
            output_dir: 输出目录
            settings: 处理设置
        """
        super().__init__()
        self.tasks = tasks
        self.output_dir = output_dir
        self.settings = settings
        self.running = True
        self.current_task = None
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 记录初始化信息
        self.log(f"[CONFIG] 初始化多任务处理线程")
        self.log(f"📁 输出目录: {output_dir}")
        self.log(f"📋 任务数量: {len(tasks)}")
    
    def get_pure_filename(self, file_path):
        """获取不带扩展名的文件名"""
        import os
        base_name = os.path.basename(file_path)
        return os.path.splitext(base_name)[0]
    
    def log(self, message):
        """记录日志并发送进度更新信号"""
        print(message)
        self.progress_updated.emit(message)
    
    def run(self):
        """运行线程，处理所有任务"""
        try:
            self.log(f"[START] 开始处理 {len(self.tasks)} 个任务")
            
            # 导入必要的模块
            try:
                from videotrans.task.trans_create import TransCreate
                from videotrans.configure import config
                from videotrans.util import tools
                self.log("[OK] 成功导入必要模块")
            except ImportError as e:
                self.log(f"[ERROR] 导入模块失败: {e}")
                self.all_finished.emit(False, f"导入模块失败: {e}")
                return
            
            # 设置全局配置
            self.log("⚙️ 设置全局配置")
            config.params['source_language'] = self.settings.get('source_language', '自动检测')
            config.params['target_language'] = self.settings.get('target_language', '中文')
            
            # 设置识别模型
            recognition_model = self.settings.get('recognition_model', 'Faster-Whisper(本地)')
            recognition_submodel = self.settings.get('recognition_submodel', 'large-v3')
            
            if "Faster-Whisper" in recognition_model:
                config.params['recognize_type'] = recognition.FASTER_WHISPER
                config.params['whisper_model'] = recognition_submodel
                self.log(f"🎙️ 设置识别模型: Faster-Whisper ({recognition_submodel})")
            elif "OpenAI-Whisper" in recognition_model:
                config.params['recognize_type'] = recognition.OPENAI_WHISPER
                config.params['whisper_model'] = recognition_submodel
                self.log(f"🎙️ 设置识别模型: OpenAI-Whisper ({recognition_submodel})")
            elif "FunASR" in recognition_model:
                config.params['recognize_type'] = recognition.FUNASR_CN
                self.log(f"🎙️ 设置识别模型: FunASR (中文优化)")
            elif "Google" in recognition_model:
                config.params['recognize_type'] = recognition.GOOGLE_SPEECH
                self.log(f"🎙️ 设置识别模型: Google语音识别")
            
            # 设置翻译模型
            translation_model = self.settings.get('translation_model', 'Google翻译')
            
            if "Google翻译" == translation_model:
                config.params['translate_type'] = translator.GOOGLE_INDEX
                self.log(f"[WEB] 设置翻译模型: Google翻译")
            elif "微软翻译" == translation_model:
                config.params['translate_type'] = translator.MICROSOFT_INDEX
                self.log(f"[WEB] 设置翻译模型: 微软翻译")
            elif "MyMemory翻译" == translation_model:
                config.params['translate_type'] = translator.MyMemoryAPI_INDEX
                self.log(f"[WEB] 设置翻译模型: MyMemory翻译")
            elif "OpenAI-GPT" == translation_model:
                config.params['translate_type'] = translator.OTT_INDEX
                self.log(f"[WEB] 设置翻译模型: OpenAI-GPT")
            elif "自由Google翻译" == translation_model:
                config.params['translate_type'] = translator.FREEGOOGLE_INDEX
                self.log(f"[WEB] 设置翻译模型: 自由Google翻译")
            elif "LibreTranslate" == translation_model:
                config.params['translate_type'] = translator.LIBRE_INDEX
                self.log(f"[WEB] 设置翻译模型: LibreTranslate")
            elif "智谱GLM4-Flash" == translation_model:
                config.params['translate_type'] = translator.GLM4FLASH_INDEX
                self.log(f"[WEB] 设置翻译模型: 智谱GLM4-Flash")
            elif "通义千问" == translation_model:
                config.params['translate_type'] = translator.QWEN257B_INDEX
                self.log(f"[WEB] 设置翻译模型: 通义千问")
            
            # 设置TTS模型
            tts_model = self.settings.get('tts_model', 'Edge-TTS')
            voice_role = self.settings.get('voice_role', '')
            
            if "Edge-TTS" in tts_model:
                config.params['tts_type'] = tts.EDGE_TTS
                config.params['voice_role'] = voice_role
                self.log(f"[SOUND] 设置TTS模型: Edge-TTS ({voice_role})")
            elif "Google-TTS" in tts_model:
                config.params['tts_type'] = tts.GOOGLE_TTS
                config.params['voice_role'] = voice_role
                self.log(f"[SOUND] 设置TTS模型: Google-TTS ({voice_role})")
            
            # 设置其他参数
            config.params['only_video'] = self.settings.get('only_video', False)
            config.params['voice_pause'] = self.settings.get('voice_pause', False)
            config.params['auto_speed'] = self.settings.get('auto_speed', True)
            config.params['auto_align'] = self.settings.get('auto_align', True)
            config.params['clear_cache'] = self.settings.get('clear_cache', False)
            
            # 处理每个任务
            success_count = 0
            failed_count = 0
            
            for i, task in enumerate(self.tasks):
                if not self.running:
                    self.log("🛑 处理被用户中断")
                    break
                
                self.current_task = task
                task_name = task.get('name', f'任务 {i+1}')
                video_path = task.get('video_path', '')
                subtitle_path = task.get('subtitle_path', '')
                
                self.log(f"\n{'='*50}")
                self.log(f"[CINEMA] 开始处理任务 {i+1}/{len(self.tasks)}: {task_name}")
                self.log(f"📺 视频文件: {video_path}")
                if subtitle_path:
                    self.log(f"[NOTE] 字幕文件: {subtitle_path}")
                
                try:
                    # 创建任务目录
                    task_output_dir = os.path.join(self.output_dir, self.get_pure_filename(video_path))
                    os.makedirs(task_output_dir, exist_ok=True)
                    
                    # 创建转换任务
                    self.log(f"[CONFIG] 创建转换任务实例")
                    trans = TransCreate()
                    
                    # 设置文件路径
                    trans.video_path = video_path
                    if subtitle_path:
                        trans.srt_path = subtitle_path
                    
                    # 设置输出目录
                    trans.output_dir = task_output_dir
                    
                    # 执行处理
                    self.log(f"[START] 开始执行转换流程")
                    result = trans.start()
                    
                    # 处理结果
                    if result:
                        self.log(f"[OK] 任务 {task_name} 处理成功")
                        success_count += 1
                        self.task_finished.emit(task_name, True, "处理成功")
                    else:
                        self.log(f"[ERROR] 任务 {task_name} 处理失败")
                        failed_count += 1
                        self.task_finished.emit(task_name, False, "处理失败")
                
                except Exception as e:
                    import traceback
                    error_detail = traceback.format_exc()
                    self.log(f"[ERROR] 任务 {task_name} 处理出错: {e}")
                    self.log(f"📋 错误详情:\n{error_detail}")
                    failed_count += 1
                    self.task_finished.emit(task_name, False, f"处理出错: {e}")
            
            # 所有任务处理完成
            self.log(f"\n{'='*50}")
            self.log(f"[STATS] 处理完成: 成功 {success_count} 个, 失败 {failed_count} 个")
            
            if success_count == len(self.tasks):
                self.all_finished.emit(True, f"所有任务处理成功")
            elif success_count > 0:
                self.all_finished.emit(True, f"部分任务处理成功: {success_count}/{len(self.tasks)}")
            else:
                self.all_finished.emit(False, f"所有任务处理失败")
                
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            self.log(f"[ERROR] 处理线程异常: {e}")
            self.log(f"📋 错误详情:\n{error_detail}")
            self.all_finished.emit(False, f"处理线程异常: {e}")
    
    def stop(self):
        """停止处理"""
        self.running = False
        self.log("⏹️ 正在停止处理...")
