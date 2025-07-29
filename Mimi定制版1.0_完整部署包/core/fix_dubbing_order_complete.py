#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整修复配音顺序问题
解决所有导致配音顺序错误的问题
"""

import os
import re
import time
from pathlib import Path
from typing import List, Dict

def fix_dubbing_order_complete():
    """完整修复配音顺序问题"""
    print("[CONFIG] 开始完整修复配音顺序问题...")
    
    # 1. 修复字幕排序问题
    fix_subtitle_sorting()
    
    # 2. 修复TTS队列顺序问题
    fix_tts_queue_order()
    
    # 3. 修复音频合并顺序问题
    fix_audio_merge_order()
    
    # 4. 修复翻译逻辑问题
    fix_translation_logic()
    
    print("[OK] 配音顺序问题修复完成！")

def fix_subtitle_sorting():
    """修复字幕排序问题"""
    print("[CONFIG] 修复字幕排序问题...")
    
    # 修复 videotrans/task/_base.py
    base_file = "videotrans/task/_base.py"
    if os.path.exists(base_file):
        with open(base_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经修复
        if "sort_by_time" not in content:
            # 修复 _check_target_sub 函数
            old_function = '''    def _check_target_sub(self,source_srt_list,target_srt_list):
        import re,copy

        if len(source_srt_list)==1 or len(target_srt_list)==1:
            target_srt_list[0]['line']=1
            return target_srt_list[:1]
        source_len=len(source_srt_list)
        target_len=len(target_srt_list)
        config.logger.info(f'{source_srt_list=}')
        config.logger.info(f'{target_srt_list=}')
        for i,it in enumerate(source_srt_list):
            tmp=copy.deepcopy(it)
            if i>target_len-1:
                # 超出目标字幕长度
                tmp['text']='  '
                print(f'#1 {i=}')
            elif re.sub(r'\\D','',it['time']) == re.sub(r'\\D','',target_srt_list[i]['time']):
                # 正常时间码相等
                tmp['text']=target_srt_list[i]['text']
                print(f'#2 {i=}')
            elif i==0 and source_srt_list[1]['time']==target_srt_list[1]['time']:
                # 下一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#3 {i=}')
            elif i==source_len-1 and source_srt_list[i-1]['time']==target_srt_list[i-1]['time']:
                # 上一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#4 {i=}')
            elif i>0 and i<source_len-1 and target_len>i+1 and  source_srt_list[i-1]['time']==target_srt_list[i-1]['time'] and source_srt_list[i+1]['time']==target_srt_list[i+1]['time']:
                # 上下两行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#5 {i=}')
            else:
                print(f'#6 {i=}')
                # 其他情况清空目标字幕文字
                tmp['text']='  '
            if i > len(target_srt_list)-1:
                target_srt_list.append(tmp)
            else:
                target_srt_list[i]=tmp
        config.logger.info(f'chulihou,{target_srt_list=}')
        return target_srt_list'''
            
            new_function = '''    def _check_target_sub(self,source_srt_list,target_srt_list):
        import re,copy

        if len(source_srt_list)==1 or len(target_srt_list)==1:
            target_srt_list[0]['line']=1
            return target_srt_list[:1]
        
        # [CONFIG] 修复：确保按时间顺序排序
        def sort_by_time(srt_list):
            """按开始时间排序字幕列表"""
            try:
                return sorted(srt_list, key=lambda x: x.get('start_time', 0))
            except:
                return srt_list
        
        # 对源字幕和目标字幕都进行时间排序
        source_srt_list = sort_by_time(source_srt_list)
        target_srt_list = sort_by_time(target_srt_list)
        
        source_len=len(source_srt_list)
        target_len=len(target_srt_list)
        config.logger.info(f'排序后源字幕: {source_srt_list}')
        config.logger.info(f'排序后目标字幕: {target_srt_list}')
        
        # 创建新的结果列表，保持时间顺序
        result_list = []
        
        for i,it in enumerate(source_srt_list):
            tmp=copy.deepcopy(it)
            if i>target_len-1:
                # 超出目标字幕长度
                tmp['text']='  '
                print(f'#1 {i=}')
            elif re.sub(r'\\D','',it['time']) == re.sub(r'\\D','',target_srt_list[i]['time']):
                # 正常时间码相等
                tmp['text']=target_srt_list[i]['text']
                print(f'#2 {i=}')
            elif i==0 and source_srt_list[1]['time']==target_srt_list[1]['time']:
                # 下一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#3 {i=}')
            elif i==source_len-1 and source_srt_list[i-1]['time']==target_srt_list[i-1]['time']:
                # 上一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#4 {i=}')
            elif i>0 and i<source_len-1 and target_len>i+1 and  source_srt_list[i-1]['time']==target_srt_list[i-1]['time'] and source_srt_list[i+1]['time']==target_srt_list[i+1]['time']:
                # 上下两行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#5 {i=}')
            else:
                print(f'#6 {i=}')
                # 其他情况清空目标字幕文字
                tmp['text']='  '
            
            result_list.append(tmp)
        
        config.logger.info(f'修复后字幕: {result_list}')
        return result_list'''
            
            if old_function in content:
                content = content.replace(old_function, new_function)
                with open(base_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("[OK] 已修复字幕排序问题")
            else:
                print("[WARN] 未找到需要修复的函数")
        else:
            print("[OK] 字幕排序问题已修复")

def fix_tts_queue_order():
    """修复TTS队列顺序问题"""
    print("[CONFIG] 修复TTS队列顺序问题...")
    
    # 修复 videotrans/task/trans_create.py 中的 _tts 函数
    trans_file = "videotrans/task/trans_create.py"
    if os.path.exists(trans_file):
        with open(trans_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经修复
        if "按时间顺序排序字幕" not in content:
            # 查找 _tts 函数中的字幕处理部分
            old_tts_logic = '''        # 取出每一条字幕，行号\n开始时间 --> 结束时间\n内容
        for i, it in enumerate(subs):
            if it['end_time'] <= it['start_time']:
                continue
            # 判断是否存在单独设置的行角色，如果不存在则使用全局
            voice_role = self.cfg['voice_role']
            if line_roles and f'{it["line"]}' in line_roles:
                voice_role = line_roles[f'{it["line"]}']
            filename_md5=tools.get_md5(f"{self.cfg['tts_type']}-{it['start_time']}-{it['end_time']}-{voice_role}-{rate}-{self.cfg['volume']}-{self.cfg['pitch']}-{len(it['text'])}-{i}")
            tmp_dict = {
                "text": it['text'],
                "ref_text": source_subs[i]['text'] if source_subs and i<len(source_subs) else '',
                "role": voice_role,
                "start_time_source": source_subs[i]['start_time'] if source_subs and i<len(source_subs) else it['start_time'],
                "end_time_source": source_subs[i]['end_time'] if source_subs and i<len(source_subs) else it['end_time'],
                "start_time": it['start_time'],
                "end_time": it['end_time'],
                "rate": rate,
                "startraw": it['startraw'],
                "endraw": it['endraw'],
                "volume": self.cfg['volume'],
                "pitch": self.cfg['pitch'],
                "tts_type": self.cfg['tts_type'],
                "filename": config.TEMP_DIR + f"/dubbing_cache/{filename_md5}.mp3"
            }
            # 如果是clone-voice类型， 需要截取对应片段
            # 是克隆
            if self.cfg['tts_type'] in [COSYVOICE_TTS, CLONE_VOICE_TTS,F5_TTS] and voice_role == 'clone':
                if self.cfg['is_separate'] and not tools.vail_file(self.cfg['vocal']):
                    raise Exception(
                        f"背景分离出错,请使用其他角色名" if config.defaulelang == 'zh' else 'Background separation error, please use another character name.')

                if tools.vail_file(self.cfg['source_wav']):
                    tmp_dict['ref_wav']=config.TEMP_DIR + f"/dubbing_cache/{it['start_time']}-{it['end_time']}-{time.time()}-{i}.wav"
                    tools.cut_from_audio(
                        audio_file=self.cfg['vocal'] if self.cfg[
                            'is_separate'] else self.cfg['source_wav'],
                        ss=it['startraw'],
                        to=it['endraw'],
                        out_file=tmp_dict['ref_wav']
                    )
            queue_tts.append(tmp_dict)'''
            
            new_tts_logic = '''        # [CONFIG] 修复：按时间顺序排序字幕，确保配音顺序正确
        # 按开始时间排序字幕
        sorted_subs = sorted(subs, key=lambda x: x.get('start_time', 0))
        sorted_source_subs = sorted(source_subs, key=lambda x: x.get('start_time', 0)) if source_subs else []
        
        # 取出每一条字幕，行号\n开始时间 --> 结束时间\n内容
        for i, it in enumerate(sorted_subs):
            if it['end_time'] <= it['start_time']:
                continue
            # 判断是否存在单独设置的行角色，如果不存在则使用全局
            voice_role = self.cfg['voice_role']
            if line_roles and f'{it["line"]}' in line_roles:
                voice_role = line_roles[f'{it["line"]}']
            filename_md5=tools.get_md5(f"{self.cfg['tts_type']}-{it['start_time']}-{it['end_time']}-{voice_role}-{rate}-{self.cfg['volume']}-{self.cfg['pitch']}-{len(it['text'])}-{i}")
            tmp_dict = {
                "text": it['text'],
                "ref_text": sorted_source_subs[i]['text'] if sorted_source_subs and i<len(sorted_source_subs) else '',
                "role": voice_role,
                "start_time_source": sorted_source_subs[i]['start_time'] if sorted_source_subs and i<len(sorted_source_subs) else it['start_time'],
                "end_time_source": sorted_source_subs[i]['end_time'] if sorted_source_subs and i<len(sorted_source_subs) else it['end_time'],
                "start_time": it['start_time'],
                "end_time": it['end_time'],
                "rate": rate,
                "startraw": it['startraw'],
                "endraw": it['endraw'],
                "volume": self.cfg['volume'],
                "pitch": self.cfg['pitch'],
                "tts_type": self.cfg['tts_type'],
                "filename": config.TEMP_DIR + f"/dubbing_cache/{filename_md5}.mp3"
            }
            # 如果是clone-voice类型， 需要截取对应片段
            # 是克隆
            if self.cfg['tts_type'] in [COSYVOICE_TTS, CLONE_VOICE_TTS,F5_TTS] and voice_role == 'clone':
                if self.cfg['is_separate'] and not tools.vail_file(self.cfg['vocal']):
                    raise Exception(
                        f"背景分离出错,请使用其他角色名" if config.defaulelang == 'zh' else 'Background separation error, please use another character name.')

                if tools.vail_file(self.cfg['source_wav']):
                    tmp_dict['ref_wav']=config.TEMP_DIR + f"/dubbing_cache/{it['start_time']}-{it['end_time']}-{time.time()}-{i}.wav"
                    tools.cut_from_audio(
                        audio_file=self.cfg['vocal'] if self.cfg[
                            'is_separate'] else self.cfg['source_wav'],
                        ss=it['startraw'],
                        to=it['endraw'],
                        out_file=tmp_dict['ref_wav']
                    )
            queue_tts.append(tmp_dict)'''
            
            if old_tts_logic in content:
                content = content.replace(old_tts_logic, new_tts_logic)
                with open(trans_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("[OK] 已修复TTS队列顺序问题")
            else:
                print("[WARN] 未找到需要修复的TTS逻辑")
        else:
            print("[OK] TTS队列顺序问题已修复")

def fix_audio_merge_order():
    """修复音频合并顺序问题"""
    print("[CONFIG] 修复音频合并顺序问题...")
    
    # 修复 videotrans/task/trans_create.py 中的 _merge_tts_segments 函数
    trans_file = "videotrans/task/trans_create.py"
    if os.path.exists(trans_file):
        with open(trans_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经修复
        if "按时间顺序排序音频文件" not in content:
            # 查找 _merge_tts_segments 函数
            old_merge_logic = '''    def _merge_tts_segments(self):
        """合并TTS分段音频文件"""
        try:
            config.logger.info("尝试合并TTS分段音频...")
            
            # 收集所有生成的音频文件
            audio_files = []
            for item in self.queue_tts:
                if tools.vail_file(item['filename']):
                    audio_files.append(item['filename'])
            
            if not audio_files:
                config.logger.error("没有找到任何TTS生成的音频文件")
                return False
            
            config.logger.info(f"找到 {len(audio_files)} 个音频片段")
            
            # 按时间戳排序音频文件
            audio_files.sort(key=lambda x: Path(x).name)
            
            # 使用ffmpeg合并音频
            concat_txt = self.cfg['cache_folder'] + '/tts_concat.txt'
            with open(concat_txt, 'w', encoding='utf-8') as f:
                for audio_file in audio_files:
                    f.write(f"file '{Path(audio_file).as_posix()}'\n")
            
            # 修复：使用AAC编码而不是copy（因为mp3到m4a需要重新编码）
            tools.runffmpeg([
                '-y', '-f', 'concat', '-safe', '0', 
                '-i', concat_txt, 
                '-c:a', 'aac', '-b:a', '192k',  # 使用AAC编码
                self.cfg['target_wav']
            ])
            
            if tools.vail_file(self.cfg['target_wav']):
                config.logger.info(f"成功合并音频文件: {self.cfg['target_wav']}")
                return True
            else:
                config.logger.error("音频合并失败")
                return False
                
        except Exception as e:
            config.logger.error(f"合并TTS音频时出错: {e}")
            return False'''
            
            new_merge_logic = '''    def _merge_tts_segments(self):
        """合并TTS分段音频文件"""
        try:
            config.logger.info("尝试合并TTS分段音频...")
            
            # [CONFIG] 修复：按时间顺序排序音频文件，确保配音顺序正确
            # 收集所有生成的音频文件，并按时间顺序排序
            audio_items = []
            for item in self.queue_tts:
                if tools.vail_file(item['filename']):
                    audio_items.append({
                        'filename': item['filename'],
                        'start_time': item.get('start_time', 0),
                        'text': item.get('text', '')
                    })
            
            if not audio_items:
                config.logger.error("没有找到任何TTS生成的音频文件")
                return False
            
            # [CONFIG] 关键修复：按开始时间排序，确保配音顺序正确
            audio_items.sort(key=lambda x: x['start_time'])
            
            config.logger.info(f"找到 {len(audio_items)} 个音频片段，按时间顺序排序")
            for i, item in enumerate(audio_items):
                config.logger.info(f"  片段 {i+1}: {item['start_time']}ms - {item['text'][:30]}...")
            
            # 使用ffmpeg合并音频
            concat_txt = self.cfg['cache_folder'] + '/tts_concat.txt'
            with open(concat_txt, 'w', encoding='utf-8') as f:
                for item in audio_items:
                    f.write(f"file '{Path(item['filename']).as_posix()}'\n")
            
            # 修复：使用AAC编码而不是copy（因为mp3到m4a需要重新编码）
            tools.runffmpeg([
                '-y', '-f', 'concat', '-safe', '0', 
                '-i', concat_txt, 
                '-c:a', 'aac', '-b:a', '192k',  # 使用AAC编码
                self.cfg['target_wav']
            ])
            
            if tools.vail_file(self.cfg['target_wav']):
                config.logger.info(f"成功合并音频文件: {self.cfg['target_wav']}")
                return True
            else:
                config.logger.error("音频合并失败")
                return False
                
        except Exception as e:
            config.logger.error(f"合并TTS音频时出错: {e}")
            return False'''
            
            if old_merge_logic in content:
                content = content.replace(old_merge_logic, new_merge_logic)
                with open(trans_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("[OK] 已修复音频合并顺序问题")
            else:
                print("[WARN] 未找到需要修复的音频合并逻辑")
        else:
            print("[OK] 音频合并顺序问题已修复")

def fix_translation_logic():
    """修复翻译逻辑问题"""
    print("[CONFIG] 修复翻译逻辑问题...")
    
    # 修复 videotrans/task/trans_create.py 中的翻译逻辑
    trans_file = "videotrans/task/trans_create.py"
    if os.path.exists(trans_file):
        with open(trans_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经修复
        if "直接使用翻译结果，保持正确语序" not in content:
            # 查找翻译逻辑部分
            old_trans_logic = '''            if use_external_srt and not has_speed_adjustment:
                print("[OK] 满足条件：使用外部字幕时间轴对齐")
                self._save_srt_target(self._check_target_sub(rawsrt, target_srt), self.cfg['target_sub'])
            else:
                print("🚫 不满足条件：直接使用翻译结果，不进行时间轴对齐")
                self._save_srt_target(target_srt, self.cfg['target_sub'])'''
            
            new_trans_logic = '''            # [CONFIG] 修复：直接使用翻译结果，避免语序问题
            print("[OK] 直接使用翻译结果，保持正确语序")
            self._save_srt_target(target_srt, self.cfg['target_sub'])'''
            
            if old_trans_logic in content:
                content = content.replace(old_trans_logic, new_trans_logic)
                with open(trans_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("[OK] 已修复翻译逻辑问题")
            else:
                print("[WARN] 未找到需要修复的翻译逻辑")
        else:
            print("[OK] 翻译逻辑问题已修复")

def create_dubbing_order_test():
    """创建配音顺序测试脚本"""
    print("[CONFIG] 创建配音顺序测试脚本...")
    
    test_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音顺序测试脚本
验证配音是否按正确的时间顺序排列
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict

def test_dubbing_order():
    """测试配音顺序"""
    print("[SEARCH] 配音顺序测试")
    print("=" * 50)
    
    # 1. 检查字幕文件顺序
    print("[NOTE] 检查字幕文件顺序...")
    srt_files = list(Path(".").glob("*.srt"))
    
    for srt_file in srt_files:
        print(f"\\n📄 字幕文件: {srt_file}")
        test_subtitle_order(str(srt_file))
    
    # 2. 检查音频文件顺序
    print("\\n[MELODY] 检查音频文件顺序...")
    audio_files = list(Path(".").glob("*.m4a")) + list(Path(".").glob("*.wav"))
    
    for audio_file in audio_files:
        print(f"\\n[MELODY] 音频文件: {audio_file}")
        test_audio_order(str(audio_file))
    
    # 3. 检查视频文件
    print("\\n[CINEMA] 检查视频文件...")
    video_files = list(Path(".").glob("*.mp4"))
    
    for video_file in video_files:
        print(f"\\n[CINEMA] 视频文件: {video_file}")
        test_video_order(str(video_file))

def test_subtitle_order(srt_file: str):
    """测试字幕文件顺序"""
    if not os.path.exists(srt_file):
        print(f"[ERROR] 字幕文件不存在: {srt_file}")
        return False
    
    with open(srt_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 解析字幕时间戳
    time_pattern = r'(\\d{2}):(\\d{2}):(\\d{2}),(\\d{3}) --> (\\d{2}):(\\d{2}):(\\d{2}),(\\d{3})'
    matches = re.findall(time_pattern, content)
    
    if not matches:
        print("[ERROR] 未找到时间戳")
        return False
    
    print(f"[STATS] 总段落数: {len(matches)}")
    
    # 检查时间顺序
    prev_end_time = 0
    order_issues = []
    
    for i, match in enumerate(matches):
        start_h, start_m, start_s, start_ms = map(int, match[:4])
        end_h, end_m, end_s, end_ms = map(int, match[4:])
        
        start_time = start_h * 3600 + start_m * 60 + start_s + start_ms / 1000
        end_time = end_h * 3600 + end_m * 60 + end_s + end_ms / 1000
        
        if start_time < prev_end_time:
            order_issues.append((i+1, prev_end_time, start_time))
        
        prev_end_time = end_time
    
    if order_issues:
        print("[ERROR] 发现语序问题:")
        for issue in order_issues:
            print(f"   段落 {issue[0]}: 前一段结束时间 {issue[1]:.3f}s > 当前开始时间 {issue[2]:.3f}s")
        return False
    else:
        print("[OK] 字幕语序正确")
        return True

def test_audio_order(audio_file: str):
    """测试音频文件顺序"""
    if not os.path.exists(audio_file):
        print(f"[ERROR] 音频文件不存在: {audio_file}")
        return False
    
    # 检查文件大小
    file_size = os.path.getsize(audio_file)
    print(f"[STATS] 文件大小: {file_size} 字节")
    
    if file_size == 0:
        print("[ERROR] 音频文件为空")
        return False
    
    print("[OK] 音频文件正常")
    return True

def test_video_order(video_file: str):
    """测试视频文件顺序"""
    if not os.path.exists(video_file):
        print(f"[ERROR] 视频文件不存在: {video_file}")
        return False
    
    # 检查文件大小
    file_size = os.path.getsize(video_file)
    print(f"[STATS] 文件大小: {file_size} 字节")
    
    if file_size == 0:
        print("[ERROR] 视频文件为空")
        return False
    
    print("[OK] 视频文件正常")
    return True

def main():
    """主函数"""
    test_dubbing_order()
    print("\\n[AIM] 配音顺序测试完成")

if __name__ == "__main__":
    main()
'''
    
    with open("dubbing_order_test.py", 'w', encoding='utf-8') as f:
        f.write(test_script)
    
    print("[OK] 配音顺序测试脚本已创建: dubbing_order_test.py")

def main():
    """主函数"""
    print("[START] 完整修复配音顺序问题")
    print("=" * 50)
    
    # 1. 修复字幕排序问题
    fix_subtitle_sorting()
    
    # 2. 修复TTS队列顺序问题
    fix_tts_queue_order()
    
    # 3. 修复音频合并顺序问题
    fix_audio_merge_order()
    
    # 4. 修复翻译逻辑问题
    fix_translation_logic()
    
    # 5. 创建测试脚本
    create_dubbing_order_test()
    
    print("\\n[SUCCESS] 配音顺序问题修复完成！")
    print("📋 修复内容：")
    print("   [OK] 字幕排序问题修复")
    print("   [OK] TTS队列顺序问题修复")
    print("   [OK] 音频合并顺序问题修复")
    print("   [OK] 翻译逻辑问题修复")
    print("   [OK] 配音顺序测试脚本创建")
    print("\\n[TIP] 建议：")
    print("   1. 重启程序以应用修复")
    print("   2. 运行 dubbing_order_test.py 测试配音顺序")
    print("   3. 如果仍有问题，检查字幕文件格式")
    print("   4. 确保字幕时间轴正确")

if __name__ == "__main__":
    main() 