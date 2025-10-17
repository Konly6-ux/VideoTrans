import json
import time
import re
from pathlib import Path
from typing import Union, List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from videotrans.configure import config
from videotrans.configure._base import BaseCon
from videotrans.configure._except import IPLimitExceeded
from videotrans.util import tools


class BaseTrans(BaseCon):

    def __init__(self,
                 text_list: Union[List, str] = "",
                 target_language_name="",# AI翻译渠道下是语言名称，其他渠道下是语言代码
                 inst=None,
                 source_code="",
                 uuid=None,
                 is_test=False,
                 target_code=""
                 ):
        # 目标语言，语言代码或文字名称
        super().__init__()
        self.api_url = ''
        self.target_language_name = target_language_name
        # trans_create实例
        self.inst = inst
        # 原始语言代码
        self.source_code = source_code
        self.target_code = target_code
        # 任务文件绑定id
        self.uuid = uuid
        # 用于测试
        self.is_test = is_test
        #
        self.error = ""
        self.error_code=0
        # 同时翻译字幕条数
        self.trans_thread = int(config.settings.get('trans_thread', 5))
        # 出错重试次数
        self.retry = int(config.settings.get('retries', 2))
        # 每次翻译请求完成后等待秒数
        self.wait_sec = float(config.settings.get('translation_wait', 0))
        # 当前已重试次数
        self.iter_num = 0
        # 原始需翻译的字符串或字幕list
        self.text_list = text_list
        # 翻译后的结果文本存储
        self.target_list = []
        # 如果 text_list 不是字符串则是字幕格式
        self.is_srt = False if isinstance(text_list, str) else True
        # 非AI翻译时强制设为False，是AI翻译时根据配置确定
        self.aisendsrt = config.settings.get('aisendsrt', False)
        self.refine3=True if self.aisendsrt and not self.is_test and config.settings.get('refine3',False) else False
        # 整理待翻译的文字为 List[str]
        self.split_source_text = []
        self.proxies = None
        self.model_name=""
        
        # [NEW] 智能翻译配置
        self.smart_batch_enabled = True  # 启用智能批量翻译
        self.max_batch_length = 800      # 最大批量长度
        self.max_batch_count = 8         # 最大批量数量
        self.min_batch_length = 20       # 最小批量长度
        self.parallel_workers = 3        # 并行工作线程数
        
        # [NEW] 强制启用智能翻译（覆盖aisendsrt限制）
        self.force_smart_translation = True

    # 发出请求获取内容 data=[text1,text2,text] | text
    def _item_task(self, data: Union[List[str], str]) -> str:
        raise Exception('The method must be')

    def _exit(self):
        if config.exit_soft or (config.current_status != 'ing' and config.box_trans != 'ing' and not self.is_test):
            return True
        return False

    # [NEW] 智能字幕分组策略
    def smart_group_subtitles(self, subtitles: List[Dict]) -> List[List[Dict]]:
        """
        智能分组：按长度和数量双重限制，确保AI能正确分割
        """
        if not subtitles:
            return []
            
        groups = []
        current_group = []
        current_length = 0
        
        for sub in subtitles:
            sub_text = sub.get('text', '')
            sub_length = len(sub_text)
            
            # 如果单条字幕过长，单独成组
            if sub_length > self.max_batch_length:
                if current_group:
                    groups.append(current_group)
                    current_group = []
                    current_length = 0
                groups.append([sub])
                continue
                
            # 如果当前组已满，创建新组
            if (len(current_group) >= self.max_batch_count or 
                current_length + sub_length > self.max_batch_length):
                if current_group:
                    groups.append(current_group)
                    current_group = []
                    current_length = 0
                    
            current_group.append(sub)
            current_length += sub_length
        
        if current_group:
            groups.append(current_group)
        
        config.logger.info(f"[SMART_GROUP] 字幕分组完成: 共{len(subtitles)}条字幕，分为{len(groups)}组")
        for i, group in enumerate(groups):
            config.logger.info(f"[SMART_GROUP] 组{i+1}: {len(group)}条字幕，总长度{sum(len(sub.get('text', '')) for sub in group)}字符")
        
        return groups

    # [NEW] 创建智能分隔符
    def create_smart_separator(self, group: List[Dict]) -> str:
        """
        为每组字幕创建智能分隔符，确保AI翻译后能准确分割
        """
        separator = "|||"  # 特殊分隔符
        srt_text = ""
        
        for i, sub in enumerate(group):
            # 添加序号标记和特殊分隔符
            srt_text += f"[{i+1:02d}] {sub['text']}\n{separator}\n"
        
        return srt_text.strip()

    # [NEW] 智能解析翻译结果
    def parse_smart_result(self, result: str, group_size: int) -> List[str]:
        """
        解析智能翻译结果，移除分隔符和序号标记
        """
        try:
            # 使用正则表达式分割结果
            import re
            
            # 匹配模式：序号标记 + 内容 + 分隔符
            # 支持多种序号格式：[01], [02], 【07】, 【05】等
            pattern = r'[\[【](\d+)[\]】]\s*(.*?)(?:\s*\|{3}|$)'
            matches = re.findall(pattern, result, re.DOTALL)
            
            if len(matches) == group_size:
                config.logger.info(f"[PARSE] 正则分割结果: 找到{len(matches)}个匹配项，期望{group_size}个")
                # 提取纯文本内容，移除序号和分隔符
                parsed_results = []
                for match in matches:
                    # match[0] 是序号，match[1] 是内容
                    content = match[1].strip()
                    # 进一步清理可能的残留标记
                    content = re.sub(r'^\|{3}\s*', '', content)  # 移除开头的分隔符
                    content = re.sub(r'\s*\|{3}\s*$', '', content)  # 移除结尾的分隔符
                    # 移除任何残留的序号标记（包括【】格式）
                    content = re.sub(r'[\[【]\d+[\]】]\s*', '', content)
                    # 移除多余的空白字符
                    content = re.sub(r'\s+', ' ', content).strip()
                    parsed_results.append(content)
                
                config.logger.info(f"[PARSE] 解析成功，返回{len(parsed_results)}个结果")
                return parsed_results
            else:
                config.logger.warning(f"[PARSE] 正则分割结果数量不匹配: 期望{group_size}，实际{len(matches)}")
                # 使用备用解析方案
                return self.fallback_parsing(result, group_size)
                
        except Exception as e:
            config.logger.error(f"[PARSE] 智能解析失败: {e}")
            return self.fallback_parsing(result, group_size)

    def fallback_parsing(self, result: str, group_size: int) -> List[str]:
        """
        备用解析方案：按换行符分割并清理标记
        """
        try:
            config.logger.info(f"[FALLBACK] 使用备用解析方案")
            
            # 按换行符分割
            lines = result.strip().split('\n')
            cleaned_lines = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # 清理各种序号标记
                # 移除 [01], [02] 等格式
                line = re.sub(r'\[\d+\]\s*', '', line)
                # 移除 【07】, 【05】 等格式
                line = re.sub(r'【\d+】\s*', '', line)
                # 移除 ||| 分隔符
                line = re.sub(r'\s*\|{3}\s*', '', line)
                # 移除多余的空白字符
                line = re.sub(r'\s+', ' ', line).strip()
                
                if line:  # 只添加非空行
                    cleaned_lines.append(line)
            
            # 如果清理后的行数不够，尝试其他分割方法
            if len(cleaned_lines) < group_size:
                config.logger.warning(f"[FALLBACK] 清理后行数不足: {len(cleaned_lines)} < {group_size}")
                # 尝试按 ||| 分割
                if '|||' in result:
                    parts = result.split('|||')
                    cleaned_lines = []
                    for part in parts:
                        part = part.strip()
                        if part:
                            # 清理序号标记
                            part = re.sub(r'[\[【]\d+[\]】]\s*', '', part)
                            part = re.sub(r'\s+', ' ', part).strip()
                            if part:
                                cleaned_lines.append(part)
            
            # 确保结果数量正确
            if len(cleaned_lines) >= group_size:
                config.logger.info(f"[FALLBACK] 备用解析成功，返回{len(cleaned_lines)}个结果")
                return cleaned_lines[:group_size]  # 只返回需要的数量
            else:
                config.logger.error(f"[FALLBACK] 备用解析失败，无法获得足够的结果: {len(cleaned_lines)} < {group_size}")
                # 返回原始结果，但清理标记
                return [re.sub(r'[\[【]\d+[\]】]\s*', '', result).strip()]
                
        except Exception as e:
            config.logger.error(f"[FALLBACK] 备用解析异常: {e}")
            # 最后的回退：返回清理后的原始结果
            return [re.sub(r'[\[【]\d+[\]】]\s*', '', result).strip()]

    # [NEW] 智能批量翻译
    def smart_batch_translate(self, group: List[Dict]) -> List[str]:
        """
        智能批量翻译：根据字幕特征选择最佳翻译策略
        """
        if not group:
            return []
            
        avg_length = sum(len(sub.get('text', '')) for sub in group) / len(group)
        group_size = len(group)
        
        config.logger.info(f"[SMART_BATCH] 组信息: {group_size}条字幕，平均长度{avg_length:.1f}字符")
        
        # 策略选择
        if avg_length <= self.min_batch_length and group_size <= 3:
            # 短字幕组：合并翻译
            config.logger.info(f"[SMART_BATCH] 选择合并翻译策略")
            return self.batch_translate(group)
        elif avg_length > self.max_batch_length or group_size == 1:
            # 长字幕组：逐条翻译
            config.logger.info(f"[SMART_BATCH] 选择逐条翻译策略")
            return self.individual_translate(group)
        else:
            # 混合组：智能批量翻译
            config.logger.info(f"[SMART_BATCH] 选择智能批量翻译策略")
            return self.intelligent_batch_translate(group)

    # [NEW] 合并翻译策略
    def batch_translate(self, group: List[Dict]) -> List[str]:
        """
        合并翻译：将多条短字幕合并后翻译
        """
        try:
            # 创建智能分隔符
            combined_text = self.create_smart_separator(group)
            
            # 调用翻译API
            result = self._item_task(combined_text)
            
            # 解析结果
            return self.parse_smart_result(result, len(group))
            
        except Exception as e:
            config.logger.error(f"[BATCH_TRANSLATE] 合并翻译失败: {e}")
            # 失败时降级到逐条翻译
            return self.individual_translate(group)

    # [NEW] 逐条翻译策略
    def individual_translate(self, group: List[Dict]) -> List[str]:
        """
        逐条翻译：每条字幕单独翻译，确保准确性
        """
        results = []
        for i, sub in enumerate(group):
            try:
                config.logger.info(f"[INDIVIDUAL] 翻译字幕 {i+1}: {sub.get('text', '')[:50]}...")
                
                # 单独翻译每条字幕
                result = self._item_task(sub['text'])
                results.append(result.strip())
                
                config.logger.info(f"[INDIVIDUAL] 字幕 {i+1} 翻译完成")
                
            except Exception as e:
                config.logger.error(f"[INDIVIDUAL] 字幕 {i+1} 翻译失败: {e}")
                # 翻译失败，保留原文
                results.append(sub.get('text', ''))
        
        return results

    # [NEW] 智能批量翻译策略
    def intelligent_batch_translate(self, group: List[Dict]) -> List[str]:
        """
        智能批量翻译：使用分隔符确保准确分割
        """
        try:
            # 创建智能分隔符
            combined_text = self.create_smart_separator(group)
            
            # 调用翻译API
            result = self._item_task(combined_text)
            
            # 解析结果
            return self.parse_smart_result(result, len(group))
            
        except Exception as e:
            config.logger.error(f"[INTELLIGENT_BATCH] 智能批量翻译失败: {e}")
            # 失败时降级到逐条翻译
            return self.individual_translate(group)

    # [NEW] 优化的翻译流水线
    def optimized_translation_pipeline(self, subtitles: List[Dict]) -> List[str]:
        """
        优化的翻译流水线，包含额外的序号清理
        """
        try:
            config.logger.info(f"[PIPELINE] 开始智能翻译流水线，共{len(subtitles)}条字幕")
            
            # 智能分组
            groups = self.smart_group_subtitles(subtitles)
            config.logger.info(f"[PIPELINE] 字幕分组完成: 共{len(subtitles)}条字幕，分为{len(groups)}组")
            
            # [HOT] 修复：按顺序处理各组，确保结果顺序正确
            all_results = []
            for group_idx, group in enumerate(groups):
                try:
                    config.logger.info(f"[PIPELINE] 处理组 {group_idx + 1}/{len(groups)}")
                    
                    # 处理当前组
                    group_results = self.smart_batch_translate(group)
                    
                    # [ENHANCED] 额外的序号清理
                    cleaned_group_results = self._enhanced_cleaning(group_results)
                    all_results.extend(cleaned_group_results)
                    
                    config.logger.info(f"[PIPELINE] 组{group_idx + 1}处理完成，返回{len(cleaned_group_results)}个结果")
                    
                except Exception as e:
                    config.logger.error(f"[PIPELINE] 组{group_idx + 1}处理失败: {e}")
                    # 回退到逐行翻译
                    fallback_results = self._fallback_line_by_line(group)
                    all_results.extend(fallback_results)
                    config.logger.info(f"[PIPELINE] 组{group_idx + 1}回退到逐行翻译，返回{len(fallback_results)}个结果")
            
            # 最终验证和清理
            final_results = self._final_cleaning(all_results, len(subtitles))
            
            config.logger.info(f"[PIPELINE] 翻译流水线完成，返回{len(final_results)}个结果")
            return final_results
            
        except Exception as e:
            config.logger.error(f"[PIPELINE] 翻译流水线失败: {e}")
            # 回退到逐行翻译
            return self._fallback_line_by_line(subtitles)
    
    def _enhanced_cleaning(self, results: List[str]) -> List[str]:
        """
        增强的序号清理，确保TTS阶段不会包含任何序号标记
        """
        import re
        cleaned_results = []
        
        for result in results:
            if not result:
                continue
                
            # 清理各种序号标记
            cleaned = result
            
            # 移除 [01], [02] 等格式
            cleaned = re.sub(r'\[\d+\]\s*', '', cleaned)
            # 移除 【07】, 【05】 等格式
            cleaned = re.sub(r'【\d+】\s*', '', cleaned)
            # 移除 ||| 分隔符
            cleaned = re.sub(r'\s*\|{3}\s*', '', cleaned)
            # 移除多余的空白字符
            cleaned = re.sub(r'\s+', ' ', cleaned).strip()
            
            if cleaned:
                cleaned_results.append(cleaned)
                config.logger.debug(f"[CLEANING] 清理结果: '{result}' -> '{cleaned}'")
        
        return cleaned_results
    
    def _final_cleaning(self, results: List[str], expected_count: int) -> List[str]:
        """
        最终清理和验证
        """
        config.logger.info(f"[FINAL_CLEANING] 开始最终清理，期望{expected_count}个结果，实际{len(results)}个")
        
        # 确保结果数量正确
        if len(results) != expected_count:
            config.logger.warning(f"[FINAL] 结果数量不匹配: 期望{expected_count}，实际{len(results)}")
            
            if len(results) > expected_count:
                # 截取前N个结果
                results = results[:expected_count]
                config.logger.info(f"[FINAL] 截断多余结果，现在有{len(results)}个")
            elif len(results) < expected_count:
                # 用空字符串填充
                results.extend([''] * (expected_count - len(results)))
                config.logger.info(f"[FINAL] 补充空结果，现在有{len(results)}个")
        
        # 最终验证：确保没有任何序号标记
        import re
        final_results = []
        for i, result in enumerate(results):
            # 最后一次清理
            cleaned = re.sub(r'[\[【]\d+[\]】]\s*', '', result)
            cleaned = re.sub(r'\s*\|{3}\s*', '', cleaned)
            cleaned = re.sub(r'\s+', ' ', cleaned).strip()
            final_results.append(cleaned)
            
            # 记录清理结果
            if result != cleaned:
                config.logger.info(f"[FINAL] 字幕{i+1}清理: '{result[:30]}...' -> '{cleaned[:30]}...'")
            
            # 如果清理后仍有标记，记录警告
            if re.search(r'[\[【]\d+[\]】]', cleaned):
                config.logger.warning(f"[FINAL] 警告：结果仍包含序号标记: '{cleaned}'")
        
        config.logger.info(f"[FINAL_CLEANING] 最终清理完成，返回{len(final_results)}个结果")
        return final_results
    
    def _fallback_line_by_line(self, subtitles: List[Dict]) -> List[str]:
        """
        回退到逐行翻译
        """
        config.logger.info(f"[FALLBACK] 回退到逐行翻译模式")
        results = []
        
        for subtitle in subtitles:
            try:
                text = subtitle.get('text', '')
                if text:
                    # 逐行翻译
                    translated = self._item_task([text])
                    # 清理序号标记
                    import re
                    cleaned = re.sub(r'[\[【]\d+[\]】]\s*', '', translated)
                    cleaned = re.sub(r'\s*\|{3}\s*', '', cleaned)
                    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
                    results.append(cleaned)
                else:
                    results.append('')
            except Exception as e:
                config.logger.error(f"[FALLBACK] 逐行翻译失败: {e}")
                results.append('')
        
        return results

    # 实际操作 # 出错时发送停止信号
    def run(self) -> Union[List, str, None]:
        # 开始对分割后的每一组进行处理
        self._signal(text="")
        
        if self.is_srt:
            # [NEW] 使用智能翻译流水线（强制启用）
            if self.smart_batch_enabled and (self.aisendsrt or self.force_smart_translation):
                config.logger.info(f"[RUN] 启用智能批量翻译，共{len(self.text_list)}条字幕")
                return self.run_smart_srt()
            else:
                # 原有逻辑
                source_text = [t['text'] for t in self.text_list] if not self.aisendsrt else self.text_list
                self.split_source_text = [source_text[i:i + self.trans_thread] for i in  range(0, len(self.text_list), self.trans_thread)]
                return self.runsrt()
        else:
            source_text = self.text_list.strip().split("\n")
            self.split_source_text = [source_text[i:i + self.trans_thread] for i in  range(0, len(source_text), self.trans_thread)]

        # 非字幕模式的处理逻辑
        for i, it in enumerate(self.split_source_text):
            # 失败后重试 self.retry 次
            while 1:
                if self._exit():
                    return
                if self.iter_num > self.retry:
                    msg = f'{"字幕翻译失败" if config.defaulelang == "zh" else " Translation Subtitles error"},{self.error}'
                    self._signal(text=msg, type="error")
                    raise Exception(msg)

                self.iter_num += 1
                if self.iter_num > 1:
                    if self.error_code==429:
                        msg='429 超出api每分钟频率限制，暂停60s后重试' if config.defaulelang=='zh' else '429 Exceeded the frequency limit of the api per minute, pause for 60s and retry'
                        self._signal(text=msg)
                        if self.inst and self.inst.status_text:
                            self.inst.status_text=msg
                        time.sleep(60)
                    else:
                        self._signal(
                            text=f"第{self.iter_num}次出错，{self.wait_sec}s后重试," if config.defaulelang == 'zh' else f'{self.iter_num} retries occurs, {self.wait_sec}s later retry')
                        time.sleep(self.wait_sec)

                try:
                    result = self._get_cache(it)
                    if not result:
                        result = tools.cleartext(self._item_task(it))
                        self._set_cache(it, result)
                    if self.inst and self.inst.precent < 75:
                        self.inst.precent += 0.01
                    # 非srt直接break
                    if not self.is_srt:
                        self.target_list.append(result)
                        self.iter_num = 0
                        self.error = ''
                        break
                    sep_res = result.split("\n")
                    raw_len = len(it)
                    sep_len = len(sep_res)

                    # [HOT] 修复：确保翻译结果数量与原始字幕数量一致
                    config.logger.info(f"[FIX] 翻译结果分割: 原始{raw_len}条，分割后{sep_len}条")
                    
                    # 如果返回数量和原始语言数量不一致，则进行修复
                    if sep_len != raw_len:
                        config.logger.warning(f"[FIX] 翻译结果数量不匹配，进行修复")
                        
                        # 如果分割结果少于原始数量，补充空结果
                        if sep_len < raw_len:
                            while len(sep_res) < raw_len:
                                sep_res.append("")
                            config.logger.info(f"[FIX] 补充空结果，现在有{len(sep_res)}条")
                        # 如果分割结果多于原始数量，截断多余部分
                        elif sep_len > raw_len:
                            sep_res = sep_res[:raw_len]
                            config.logger.info(f"[FIX] 截断多余结果，现在有{len(sep_res)}条")

                    # 严格按顺序添加翻译结果
                    for x, result_item in enumerate(sep_res):
                        if x < len(it):
                            cleaned_result = result_item.strip()
                            self.target_list.append(cleaned_result)
                            
                            # 记录翻译对应关系
                            original_text = it[x] if isinstance(it[x], str) else it[x].get('text', '')
                            config.logger.info(f"[FIX] 翻译{x+1}: '{original_text[:30]}...' -> '{cleaned_result[:30]}...'")
                            
                            self._signal(
                                text=cleaned_result + "\n",
                                type='subtitle')
                            self._signal(
                                text=config.transobj['starttrans'] + f' {i * self.trans_thread + x + 1} ')
                    
                    # 确保结果数量完全匹配
                    if len(self.target_list) < (i + 1) * self.trans_thread:
                        missing_count = (i + 1) * self.trans_thread - len(self.target_list)
                        for _ in range(missing_count):
                            self.target_list.append("")
                        config.logger.info(f"[FIX] 补充{missing_count}个空结果，确保数量匹配")
                except requests.exceptions.ProxyError as e:
                    proxy=None if not self.proxies else f'{list(self.proxies.values())[0]}'
                    raise Exception(f'代理错误请检查:{proxy=} {e}')
                except (requests.ConnectionError, requests.exceptions.RetryError, requests.Timeout) as e:
                    msg=''
                    if self.api_url:
                        msg = f'无法连接当前API:{self.api_url} ' if config.defaulelang == 'zh' else f'Check API:{self.api_url} '
                    raise IPLimitExceeded(msg=msg+str(e), name=self.__class__.__name__)
                except Exception as e:
                    self.error = f'{e}'
                    config.logger.exception(e, exc_info=True)
                else:
                    # 成功 未出错
                    self.error = ''
                    self.error_code=0
                    self.iter_num = 0
                    if self.inst and self.inst.status_text:
                        self.inst.status_text='字幕翻译中' if config.defaulelang=='zh' else 'Translation of subtitles'
                finally:
                    time.sleep(self.wait_sec)
                if self.iter_num == 0:
                    # 未出错跳过while
                    break
        # 恢复原代理设置
        if self.shound_del:
            self._set_proxy(type='del')
        # text_list是字符串
        if not self.is_srt:
            return "\n".join(self.target_list)

        max_i = len(self.target_list)
        # 出错次数大于原一半
        if max_i < len(self.text_list) / 2:
            msg = f'{config.transobj["fanyicuowu2"]}:{self.error}'
            self._signal(text=msg, type="error")
            raise Exception(f'[{self.__class__.__name__}]:{msg}')

        # [HOT] 修复：确保翻译结果与原始字幕严格一一对应，保持时间顺序
        config.logger.info(f"[FIX] 开始修复字幕顺序对应关系")
        config.logger.info(f"[FIX] 原始字幕数量: {len(self.text_list)}")
        config.logger.info(f"[FIX] 翻译结果数量: {len(self.target_list)}")
        
        # 验证翻译结果数量
        if len(self.target_list) != len(self.text_list):
            config.logger.error(f"[FIX] 翻译结果数量不匹配: 期望{len(self.text_list)}，实际{len(self.target_list)}")
            # 如果数量不匹配，尝试修复
            if len(self.target_list) < len(self.text_list):
                # 补充空结果
                while len(self.target_list) < len(self.text_list):
                    self.target_list.append("")
            else:
                # 截断多余结果
                self.target_list = self.target_list[:len(self.text_list)]
        
        # 严格按索引对应，确保顺序正确
        for i, it in enumerate(self.text_list):
            if i < len(self.target_list):
                original_text = it.get('text', '')
                translated_text = self.target_list[i].strip()
                
                # 记录翻译对应关系
                config.logger.info(f"[FIX] 字幕{i+1}: '{original_text[:30]}...' -> '{translated_text[:30]}...'")
                
                self.text_list[i]['text'] = translated_text
            else:
                self.text_list[i]['text'] = ""
        
        config.logger.info(f"[FIX] 字幕顺序修复完成")
        return self.text_list

    # [NEW] 智能字幕翻译方法
    def run_smart_srt(self):
        """
        智能字幕翻译：使用智能分组和分隔符确保翻译结果与输入格式完全一致
        """
        config.logger.info(f"[SMART_SRT] 开始智能字幕翻译，共{len(self.text_list)}条字幕")
        
        try:
            # 使用优化的翻译流水线
            translated_texts = self.optimized_translation_pipeline(self.text_list)
            
            # 验证结果数量
            if len(translated_texts) != len(self.text_list):
                config.logger.error(f"[SMART_SRT] 结果数量不匹配: 期望{len(self.text_list)}，实际{len(translated_texts)}")
                raise Exception(f"翻译结果数量不匹配: {len(translated_texts)} != {len(self.text_list)}")
            
            # 更新字幕文本，保持原有格式
            for i, (subtitle, translated_text) in enumerate(zip(self.text_list, translated_texts)):
                # 保持原有的所有字段，只更新文本内容
                original_text = subtitle.get('text', '')
                subtitle['text'] = translated_text.strip()
                
                # 记录翻译对应关系
                config.logger.info(f"[SMART_SRT] 字幕{i+1}: '{original_text[:30]}...' -> '{translated_text[:30]}...'")
                
                # 记录翻译进度
                if self.inst and self.inst.precent < 75:
                    self.inst.precent += 0.1
                
                # 发送翻译进度信号
                self._signal(text=translated_text, type='subtitle')
                self._signal(text=config.transobj['starttrans'] + f' {i + 1} ')
            
            config.logger.info(f"[SMART_SRT] 智能字幕翻译完成，共{len(self.text_list)}条字幕")
            return self.text_list
            
        except Exception as e:
            config.logger.error(f"[SMART_SRT] 智能字幕翻译失败: {e}")
            # 失败时降级到原有方法
            config.logger.warning(f"[SMART_SRT] 降级到原有字幕翻译方法")
            return self.runsrt()

    # 发送完整字幕格式内容进行翻译
    def runsrt(self):
        result_srt_str_list = []
        for i, it in enumerate(self.split_source_text):
            # 失败后重试 self.retry 次
            while 1:
                if self._exit():
                    return
                if self.iter_num > self.retry:
                    msg = f'{"字幕翻译阶段失败" if config.defaulelang == "zh" else " Translate subtitles error "},{self.error}'
                    self._signal(text=msg, type="error")
                    raise Exception(msg)

                self.iter_num += 1
                if self.iter_num > 1:
                    if self.error_code==429:
                        msg='429 超出api每分钟频率限制，暂停60s后重试' if config.defaulelang=='zh' else '429 Exceeded the frequency limit of the api per minute, pause for 60s and retry'
                        self._signal(text=msg)
                        if self.inst and self.inst.status_text:
                            self.inst.status_text=msg
                        time.sleep(60)
                    else:
                        self._signal(
                            text=f"第{self.iter_num}次出错，{self.wait_sec} s后重试," if config.defaulelang == 'zh' else f'{self.iter_num} retries occurs, {self.wait_sec}s later retry')
                        time.sleep(self.wait_sec)

                try:
                    # [FIX] 修复类型错误：确保it中的元素是字典格式
                    processed_items = []
                    for j, srt in enumerate(it):
                        if isinstance(srt, dict):
                            # 如果是字典格式，直接使用
                            srt['text'] = srt['text'].strip().replace("\n", " ")
                            processed_items.append(srt)
                        elif isinstance(srt, str):
                            # 如果是字符串格式，转换为字典格式
                            processed_items.append({
                                'line': j + 1,
                                'time': f"00:00:{j:02d},000 --> 00:00:{j+1:02d},000",
                                'text': srt.strip().replace("\n", " ")
                            })
                        else:
                            # 其他类型，跳过
                            config.logger.warning(f"[RUNSRT] 跳过无效字幕项: {type(srt)}")
                            continue
                    
                    if not processed_items:
                        config.logger.warning(f"[RUNSRT] 组{i}中没有有效字幕项")
                        continue
                    
                    # 构建字幕字符串
                    srt_str = "\n\n".join(
                        [f"{srtinfo['line']}\n{srtinfo['time']}\n{srtinfo['text'].strip()}" for srtinfo in processed_items])
                    
                    result = self._get_cache(srt_str)
                    if not result:                        
                        result = tools.cleartext(self._item_task(srt_str))
                        if not result.strip():
                            raise Exception('无返回翻译结果' if config.defaulelang == 'zh' else 'Translate result is empty')
                        self._set_cache(srt_str, result)

                    if self.inst and self.inst.precent < 75:
                        self.inst.precent += 0.1

                    self._signal(text=result, type='subtitle')
                    result_srt_str_list.append(result)
                except requests.exceptions.ProxyError as e:
                    proxy=None if not self.proxies else f'{list(self.proxies.values())[0]}'
                    raise Exception(f'代理错误请检查:{proxy=} {e}')
                except (requests.ConnectionError, requests.Timeout, requests.exceptions.RetryError) as e:
                    msg=''
                    if self.api_url:
                        msg = f'无法连接当前API:{self.api_url} ' if config.defaulelang == 'zh' else f'Check API:{self.api_url} '
                    raise IPLimitExceeded(msg=msg+str(e), name=self.__class__.__name__)
                except Exception as e:
                    self.error = f'{e}'
                    config.logger.exception(e, exc_info=True)
                else:
                    # 成功 未出错
                    self.error = ''
                    self.error_code=0
                    self.iter_num = 0
                    if self.inst and self.inst.status_text:
                        self.inst.status_text='字幕翻译中' if config.defaulelang=='zh' else 'Translation of subtitles'
                finally:
                    time.sleep(self.wait_sec)
                if self.iter_num == 0:
                    # 未出错跳过while
                    break

        # 恢复原代理设置
        if self.shound_del:
            self._set_proxy(type='del')
        raws_list=tools.get_subtitle_from_srt("\n\n".join(result_srt_str_list), is_file=False)
        ## new 
        
            
        
        #if not self.refine3:
        #    return raws_list
        config.logger.info(f'{raws_list=}\n{result_srt_str_list=}\n')
        for i,it in enumerate(raws_list):
            it['text']=it['text'].strip().split("\n")
            if it['text']:
                it['text']=it['text'][-1]
            if it['text'] and it['text'][0] in ['-','[']:
                it['text']=it['text'][1:]
            if it['text'] and len(it['text'])>0 and it['text'][-1] in ['-',']']:
                it['text']=it['text'][:-1]
            raws_list[i]=it
        return raws_list
        




    def _refine3_prompt(self):
        glossary=''
        if Path(config.ROOT_DIR+'/mimi_custom/glossary.txt').exists():
            glossary=Path(config.ROOT_DIR+'/mimi_custom/glossary.txt').read_text(encoding='utf-8').strip()
        if config.defaulelang=='zh':
            prompt=Path(config.ROOT_DIR+'/mimi_custom/prompts/srt/fansi3.txt').read_text(encoding='utf-8')
            glossary_prompt="""## 术语表\n严格按照以下术语表进行翻译,如果句子中出现术语,必须使用对应的翻译,而不能自由翻译：\n| 术语  | 翻译  |\n| --------- | ----- |\n"""
        else:
            prompt=Path(config.ROOT_DIR+'/mimi_custom/prompts/srt/fansi3-en.txt').read_text(encoding='utf-8')
            glossary_prompt="""## Glossary of terms\nTranslations are made strictly according to the following glossary. If a term appears in a sentence, the corresponding translation must be used, not a free translation:\n| Glossary | Translation |\n| --------- | ----- |\n"""
        
        if glossary:
            glossary="\n".join(["|"+it.replace("=",'|')+"|" for it in glossary.split('\n')])
            prompt=prompt.replace('<INPUT></INPUT>',f"""{glossary_prompt}{glossary}\n\n<INPUT></INPUT>""")
        
        return prompt

    def _set_cache(self, it, res_str):
        if not res_str.strip():
            return
        key_cache = self._get_key(it)

        file_cache = config.TEMP_DIR + f'/translate_cache/{key_cache}.txt'
        if not Path(config.TEMP_DIR + f'/translate_cache').is_dir():
            Path(config.TEMP_DIR + f'/translate_cache').mkdir(parents=True, exist_ok=True)
        Path(file_cache).write_text(res_str, encoding='utf-8')

    def _get_cache(self, it):
        if self.is_test:
            return None
        key_cache = self._get_key(it)
        file_cache = config.TEMP_DIR + f'/translate_cache/{key_cache}.txt'
        if Path(file_cache).exists():
            return Path(file_cache).read_text(encoding='utf-8')
        return None

    def _get_key(self, it):
        Path(config.TEMP_DIR + '/translate_cache').mkdir(parents=True, exist_ok=True)
        return tools.get_md5(f'{self.__class__.__name__}-{self.api_url}-{self.trans_thread}-{self.retry}-{self.wait_sec}-{self.iter_num}-{self.is_srt}-{self.aisendsrt}-{self.refine3}-{self.proxies}-{self.model_name}-{self.source_code}-{self.target_code}-{it if isinstance(it, str) else json.dumps(it)}')
