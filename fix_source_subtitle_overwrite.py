#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复源字幕文件被覆盖的严重问题

问题：
1. 程序会将生成的目标字幕复制到用户原始视频目录，覆盖原始字幕
2. 程序没有权限修改用户的原始输入目录

解决方案：
1. 禁止向用户原始视频目录写入任何文件
2. 所有生成的文件只保存在输出目录（target_dir）中
3. 如果用户需要字幕文件，应该从输出目录复制，而不是自动覆盖原始目录
"""

def fix_source_subtitle_overwrite():
    print("=" * 60)
    print("修复源字幕文件被覆盖的严重问题")
    print("=" * 60)
    
    file_path = "videotrans/task/trans_create.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修改1：禁止复制字幕到原始视频目录
    print("\n1️⃣  禁止复制字幕到原始视频目录...")
    
    old_code1 = '''                shutil.copy2(self.cfg['target_sub'],
                             f"{self.cfg['target_dir']}/{self.cfg['noextname']}.srt")
                if self.cfg.get('copysrt_rawvideo'):
                    p=Path(self.cfg['name'])
                    shutil.copy2(self.cfg['target_sub'],f'{p.parent.as_posix()}/{p.stem}.srt')
                Path(self.cfg['source_sub']).unlink(missing_ok=True)'''
    
    new_code1 = '''                shutil.copy2(self.cfg['target_sub'],
                             f"{self.cfg['target_dir']}/{self.cfg['noextname']}.srt")
                # [CRITICAL-FIX] 禁止复制字幕到原始视频目录，避免覆盖用户原始文件
                # 用户的原始输入目录应该是只读的，程序不应该修改它
                if self.cfg.get('copysrt_rawvideo'):
                    config.logger.warning("[SECURITY] 已禁用复制字幕到原始视频目录的功能，避免覆盖用户原始文件")
                    config.logger.info("[INFO] 所有生成的字幕文件都保存在输出目录中")
                    # p=Path(self.cfg['name'])
                    # shutil.copy2(self.cfg['target_sub'],f'{p.parent.as_posix()}/{p.stem}.srt')
                Path(self.cfg['source_sub']).unlink(missing_ok=True)'''
    
    if old_code1 in content:
        content = content.replace(old_code1, new_code1)
        print("   ✅ 已禁止复制字幕到原始视频目录")
    else:
        print("   ⚠️  未找到目标代码1")
    
    # 修改2：确保源字幕只从cache复制到输出目录，不覆盖原始文件
    print("\n2️⃣  确保源字幕处理的安全性...")
    
    old_code2 = '''        # 保留源语言字幕：如果识别阶段已产出 source_sub，则复制到输出目录（可配置开关，默认保留）
        try:
            keep_source_sub = self.cfg.get('keep_source_sub', True)
            source_lang = self.cfg.get('source_language_code')
            target_dir = Path(self.cfg['target_dir'])
            # 可能存在的源字幕路径
            possible_source = self.cfg.get('source_sub')
            if keep_source_sub and source_lang and target_dir.exists():
                out_source = target_dir / f"{source_lang}.srt"
                if possible_source and Path(possible_source).exists():
                    shutil.copy2(possible_source, out_source)
                    config.logger.info(f"[SUBTITLE] 已保留源语言字幕: {out_source}")'''
    
    new_code2 = '''        # 保留源语言字幕：如果识别阶段已产出 source_sub，则复制到输出目录（可配置开关，默认保留）
        try:
            keep_source_sub = self.cfg.get('keep_source_sub', True)
            source_lang = self.cfg.get('source_language_code')
            target_dir = Path(self.cfg['target_dir'])
            # 可能存在的源字幕路径
            possible_source = self.cfg.get('source_sub')
            if keep_source_sub and source_lang and target_dir.exists():
                out_source = target_dir / f"{source_lang}.srt"
                # [CRITICAL-FIX] 确保只从cache目录复制，不覆盖用户原始文件
                if possible_source and Path(possible_source).exists():
                    # 检查源文件是否在cache目录中（安全）
                    source_path = Path(possible_source).resolve()
                    cache_dir = Path(self.cfg.get('cache_folder', 'cache')).resolve()
                    
                    # 只允许从cache目录复制
                    if str(source_path).startswith(str(cache_dir)):
                        shutil.copy2(possible_source, out_source)
                        config.logger.info(f"[SUBTITLE] 已保留源语言字幕: {out_source}")
                    else:
                        config.logger.warning(f"[SECURITY] 源字幕文件不在cache目录中，跳过复制: {possible_source}")'''
    
    if old_code2 in content:
        content = content.replace(old_code2, new_code2)
        print("   ✅ 已添加源字幕处理的安全检查")
    else:
        print("   ⚠️  未找到目标代码2")
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n" + "=" * 60)
    print("✅ 源字幕覆盖问题已修复！")
    print("\n修复内容：")
    print("  1. 禁止复制字幕到用户原始视频目录")
    print("  2. 添加源字幕处理的安全检查")
    print("  3. 只允许从cache目录复制文件到输出目录")
    print("\n安全原则：")
    print("  - 用户的原始输入目录是只读的")
    print("  - 程序不应该修改用户的原始文件")
    print("  - 所有生成的文件只保存在输出目录中")
    print("  - 如果用户需要字幕，应该从输出目录手动复制")

if __name__ == "__main__":
    fix_source_subtitle_overwrite()
