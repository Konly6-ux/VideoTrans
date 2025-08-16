#!/usr/bin/env python3
"""
添加缺失的方法到sp.py文件
"""

def add_missing_methods():
    """添加缺失的方法"""
    
    # 要添加的方法
    methods_code = '''
    def check_processing_environment(self) -> dict:
        """检查处理环境并返回结果"""
        issues = []
        auto_fixes = []
        
        try:
            # 检查基本模块导入
            modules_to_check = [
                'videotrans.configure',
                'videotrans.task.trans_create',
                'videotrans.util.tools'
            ]
            
            for module in modules_to_check:
                try:
                    __import__(module)
                    self.log(f"[OK] {module} 导入成功")
                except ImportError as e:
                    issues.append(f"模块 {module} 导入失败: {e}")
            
            # 检查模型管理器
            if not hasattr(self, 'model_manager') or not self.model_manager:
                issues.append("模型管理器未初始化")
                auto_fixes.append("重新初始化模型管理器")
            
            # 检查输出目录
            if not self.current_output_dir:
                issues.append("未选择输出目录")
                auto_fixes.append("自动创建输出目录")
            elif not os.path.exists(self.current_output_dir):
                issues.append(f"输出目录不存在: {self.current_output_dir}")
                auto_fixes.append("自动创建输出目录")
            
            # 检查输入文件
            if self.single_mode_radio.isChecked():
                if not self.current_video_path:
                    issues.append("单文件模式但未选择视频文件")
                elif not os.path.exists(self.current_video_path):
                    issues.append(f"视频文件不存在: {self.current_video_path}")
            else:
                if not self.current_folder_path:
                    issues.append("批量模式但未选择源文件夹")
                elif not self.batch_tasks:
                    issues.append("批量模式但未发现有效任务")
            
            # 检查模型选择
            if not self.recognition_combo.currentText():
                issues.append("未选择识别模型")
                auto_fixes.append("自动选择默认识别模型")
            
            if not self.tts_combo.currentText():
                issues.append("未选择TTS模型")
                auto_fixes.append("自动选择默认TTS模型")
            
            if not self.voice_combo.currentText():
                issues.append("未选择配音角色")
                auto_fixes.append("自动选择默认配音角色")
            
            return {
                'success': len(issues) == 0,
                'issues': issues,
                'auto_fixes': auto_fixes
            }
            
        except Exception as e:
            return {
                'success': False,
                'issues': [f"环境检查异常: {str(e)}"],
                'auto_fixes': []
            }
    
    def apply_auto_fixes(self) -> bool:
        """应用自动修复"""
        try:
            # 重新初始化模型管理器
            if not hasattr(self, 'model_manager') or not self.model_manager:
                self.log("[CONFIG] 重新初始化模型管理器...")
                self.model_manager = ModelManager()
                self.log("[OK] 模型管理器重新初始化成功")
            
            # 自动创建输出目录
            if not self.current_output_dir:
                self.log("[CONFIG] 自动设置输出目录...")
                output_dir = os.path.join(os.getcwd(), "output")
                os.makedirs(output_dir, exist_ok=True)
                self.current_output_dir = output_dir
                self.output_dir_label.setText(f"输出目录: {output_dir}")
                self.log(f"[OK] 已自动设置输出目录: {output_dir}")
            
            # 确保输出目录存在
            if not os.path.exists(self.current_output_dir):
                self.log(f"[CONFIG] 创建输出目录: {self.current_output_dir}")
                os.makedirs(self.current_output_dir, exist_ok=True)
                self.log("[OK] 输出目录创建成功")
            
            # 自动选择模型
            if not self.recognition_combo.currentText():
                self.log("[CONFIG] 自动选择识别模型...")
                if self.recognition_combo.count() > 0:
                    self.recognition_combo.setCurrentIndex(0)
                    self.on_recognition_model_changed()
                    self.log("[OK] 已自动选择第一个识别模型")
            
            if not self.tts_combo.currentText():
                self.log("[CONFIG] 自动选择TTS模型...")
                if self.tts_combo.count() > 0:
                    self.tts_combo.setCurrentIndex(0)
                    self.on_tts_model_changed()
                    self.log("[OK] 已自动选择第一个TTS模型")
            
            if not self.voice_combo.currentText():
                self.log("[CONFIG] 自动选择配音角色...")
                if self.voice_combo.count() > 0:
                    self.voice_combo.setCurrentIndex(0)
                    self.log("[OK] 已自动选择第一个配音角色")
            
            return True
            
        except Exception as e:
            self.log(f"[ERROR] 自动修复失败: {e}")
            return False
'''
    
    # 读取sp.py文件
    with open('sp.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 找到start_processing方法的位置
    start_processing_pos = content.find('def start_processing(self):')
    if start_processing_pos == -1:
        print("[ERROR] 未找到start_processing方法")
        return False
    
    # 在start_processing方法之前插入新方法
    new_content = content[:start_processing_pos] + methods_code + '\n    ' + content[start_processing_pos:]
    
    # 写回文件
    with open('sp.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("[OK] 成功添加缺失的方法")
    return True

if __name__ == "__main__":
    add_missing_methods() 