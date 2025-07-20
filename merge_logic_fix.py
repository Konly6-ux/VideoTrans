
# 音频合并逻辑修复补丁
def apply_merge_fixes():
    """应用音频合并修复"""
    
    # 1. 确保音频文件存在且有效
    def validate_audio_file(file_path):
        """验证音频文件"""
        if not os.path.exists(file_path):
            return False
        
        file_size = os.path.getsize(file_path)
        if file_size < 1024:  # 小于1KB
            return False
        
        return True
    
    # 2. 改进的音频合并逻辑
    def improved_merge_audio(audio_files, output_file):
        """改进的音频合并"""
        valid_files = []
        
        for file_path in audio_files:
            if validate_audio_file(file_path):
                valid_files.append(file_path)
            else:
                logger.warning(f"跳过无效音频文件: {file_path}")
        
        if not valid_files:
            logger.error("没有有效的音频文件可以合并")
            return False
        
        # 使用FFmpeg合并
        concat_file = "temp_concat.txt"
        with open(concat_file, 'w', encoding='utf-8') as f:
            for file_path in valid_files:
                f.write(f"file '{file_path}'\n")
        
        try:
            cmd = [
                'ffmpeg', '-y', '-f', 'concat', '-safe', '0',
                '-i', concat_file, '-c:a', 'aac', '-b:a', '192k',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0 and os.path.exists(output_file):
                logger.info(f"音频合并成功: {output_file}")
                return True
            else:
                logger.error(f"音频合并失败: {result.stderr}")
                return False
                
        finally:
            if os.path.exists(concat_file):
                os.remove(concat_file)
    
    return improved_merge_audio
