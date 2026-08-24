# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 离线检查器模块
实现离线模式下的文本校验功能
"""

import re
from typing import List, Dict, Any, Tuple
import logging
from pathlib import Path

from .dictionary import DictionaryLoader
from .config import ConfigManager

logger = logging.getLogger(__name__)

class OfflineChecker:
    """离线检查器"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.dictionary_loader = DictionaryLoader()
        
        # 加载词典
        self.dictionary_loader.load_all_dictionaries()
        
        # 构建错误映射字典，提高查找效率
        self.wrong_chars_dict = {}
        self.confused_words_dict = {}
        
        self._build_dictionaries()
        
    def _build_dictionaries(self):
        """构建错误映射字典"""
        # 构建错字映射
        for item in self.dictionary_loader.get_wrong_chars():
            error = item.get("error", "")
            correct = item.get("correct", "")
            if error and correct:
                self.wrong_chars_dict[error] = correct
                
        # 构建易混淆词映射
        for item in self.dictionary_loader.get_confused_words():
            error = item.get("error", "")
            correct = item.get("correct", "")
            context = item.get("context", "")
            if error and correct:
                self.confused_words_dict[error] = {
                    "correct": correct,
                    "context": context
                }
                
    def check_text(self, text: str) -> List[Dict[str, Any]]:
        """
        检查文本中的错误
        
        Args:
            text: 要检查的文本
            
        Returns:
            问题列表，每个问题是一个字典
        """
        issues = []
        
        # 获取用户词典
        ignore_words = self.config_manager.get_ignore_words()
        user_error_mapping = self.config_manager.get_error_mapping()
        user_error_dict = {m["error"]: m["correct"] for m in user_error_mapping}
        
        # 获取检查类型开关
        check_types = self.config_manager.get_check_types()
        
        # 检查错字
        if check_types.get("wrong_char", True):
            wrong_char_issues = self._check_wrong_chars(text, ignore_words, user_error_dict)
            issues.extend(wrong_char_issues)
            
        # 检查别字
        if check_types.get("typo", True):
            typo_issues = self._check_confused_words(text, ignore_words, user_error_dict)
            issues.extend(typo_issues)
            
        # 检查病句
        if check_types.get("grammar", True):
            grammar_issues = self._check_grammar(text, ignore_words)
            issues.extend(grammar_issues)
            
        # 按起始位置排序
        issues.sort(key=lambda x: x.get("start", 0))
        
        # 去重（相同位置和类型保留一个）
        issues = self._deduplicate_issues(issues)
        
        # 重新编号
        for i, issue in enumerate(issues, 1):
            issue["id"] = i
            
        return issues
        
    def _check_wrong_chars(self, text: str, ignore_words: List[str], user_error_dict: Dict[str, str]) -> List[Dict[str, Any]]:
        """检查错字"""
        issues = []
        
        # 使用用户自定义错误映射，优先级更高
        all_error_dict = {**self.wrong_chars_dict, **user_error_dict}
        
        # 遍历所有错误映射
        for error, correct in all_error_dict.items():
            # 跳过忽略词
            if error in ignore_words:
                continue
                
            # 查找所有匹配位置
            start = 0
            while True:
                index = text.find(error, start)
                if index == -1:
                    break
                    
                # 创建问题对象
                issue = {
                    "type": "错字",
                    "original": error,
                    "suggestion": correct,
                    "reason": f"'{error}'为常见错别字，正确写法为'{correct}'。",
                    "start": index,
                    "end": index + len(error)
                }
                issues.append(issue)
                
                # 移动查找位置
                start = index + 1
                
        return issues
        
    def _check_confused_words(self, text: str, ignore_words: List[str], user_error_dict: Dict[str, str]) -> List[Dict[str, Any]]:
        """检查别字（易混淆词）"""
        issues = []
        
        # 遍历易混淆词
        for error, info in self.confused_words_dict.items():
            # 跳过忽略词
            if error in ignore_words:
                continue
                
            # 检查是否有用户自定义映射
            if error in user_error_dict:
                correct = user_error_dict[error]
                reason = f"用户自定义映射：'{error}'应为'{correct}'"
            else:
                correct = info["correct"]
                context = info["context"]
                reason = f"'{error}'与'{correct}'易混淆，此处应为'{correct}'（{context}）"
                
            # 查找所有匹配位置
            start = 0
            while True:
                index = text.find(error, start)
                if index == -1:
                    break
                    
                # 创建问题对象
                issue = {
                    "type": "别字",
                    "original": error,
                    "suggestion": correct,
                    "reason": reason,
                    "start": index,
                    "end": index + len(error)
                }
                issues.append(issue)
                
                # 移动查找位置
                start = index + 1
                
        return issues
        
    def _check_grammar(self, text: str, ignore_words: List[str]) -> List[Dict[str, Any]]:
        """检查病句"""
        issues = []
        
        # 获取病句规则
        grammar_rules = self.dictionary_loader.get_grammar_rules()
        
        for rule in grammar_rules:
            pattern = rule.get("pattern", "")
            description = rule.get("description", "")
            
            if not pattern:
                continue
                
            # 特殊处理：连续重复词检测使用安全算法，避免正则回溯
            if pattern == "SPECIAL_DEDUPE_CHECK":
                dedup_issues = self._safe_check_deduplicate(text, description, ignore_words)
                issues.extend(dedup_issues)
                continue
                
            try:
                # 预编译正则表达式
                compiled_pattern = re.compile(pattern)
                
                # 查找匹配，限制搜索范围避免灾难性回溯
                max_text_length = 2000  # 限制单次检查的文本长度
                if len(text) > max_text_length:
                    # 分段检查
                    segments = [text[i:i+max_text_length] for i in range(0, len(text), max_text_length)]
                    for segment_idx, segment in enumerate(segments):
                        offset = segment_idx * max_text_length
                        matches = compiled_pattern.finditer(segment)
                        for match in matches:
                            original = match.group()
                            start = match.start() + offset
                            end = match.end() + offset
                            
                            # 检查是否在忽略词中
                            should_ignore = False
                            for ignore_word in ignore_words:
                                if ignore_word in original:
                                    should_ignore = True
                                    break
                                    
                            if should_ignore:
                                continue
                                
                            # 创建问题对象
                            issue = {
                                "type": "病句",
                                "original": original,
                                "suggestion": f"建议修改：{description}",
                                "reason": description,
                                "start": start,
                                "end": end
                            }
                            issues.append(issue)
                else:
                    matches = compiled_pattern.finditer(text)
                    for match in matches:
                        original = match.group()
                        start = match.start()
                        end = match.end()
                        
                        # 检查是否在忽略词中
                        should_ignore = False
                        for ignore_word in ignore_words:
                            if ignore_word in original:
                                should_ignore = True
                                break
                                
                        if should_ignore:
                            continue
                            
                        # 创建问题对象
                        issue = {
                            "type": "病句",
                            "original": original,
                            "suggestion": f"建议修改：{description}",
                            "reason": description,
                            "start": start,
                            "end": end
                        }
                        issues.append(issue)
                    
            except re.error as e:
                logger.error(f"正则表达式错误: {pattern}, 错误: {e}")
                continue
            except (MemoryError, RecursionError) as e:
                logger.error(f"正则表达式执行失败: {pattern}, 错误: {e}")
                continue
                
        return issues
        
    def _safe_check_deduplicate(self, text: str, description: str, ignore_words: List[str]) -> List[Dict[str, Any]]:
        """
        安全检测连续重复词（O(n)时间复杂度，避免正则灾难性回溯）
        
        通过滑动窗口方式查找重复子串，每次固定子串长度，扫描整个文本。
        """
        issues = []
        text_len = len(text)
        
        # 检查长度2~10的重复子串（太长的重复不常见）
        for seg_len in range(2, min(11, text_len // 2 + 1)):
            i = 0
            while i <= text_len - seg_len * 2:
                seg = text[i:i + seg_len]
                
                # 统计连续重复次数
                count = 1
                j = i + seg_len
                while j + seg_len <= text_len and text[j:j + seg_len] == seg:
                    count += 1
                    j += seg_len
                
                if count >= 2:
                    original = text[i:j]
                    
                    # 检查是否在忽略词中
                    should_ignore = False
                    for ignore_word in ignore_words:
                        if ignore_word in original:
                            should_ignore = True
                            break
                    
                    if not should_ignore:
                        issue = {
                            "type": "病句",
                            "original": original,
                            "suggestion": f"建议修改：{description}",
                            "reason": description,
                            "start": i,
                            "end": j
                        }
                        issues.append(issue)
                    
                    # 跳过已检测区域
                    i = j
                else:
                    i += 1
                    
        return issues
        
    def _deduplicate_issues(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """去重（相同位置和类型保留一个）"""
        seen = set()
        unique_issues = []
        
        for issue in issues:
            key = (issue["start"], issue["end"], issue["type"])
            if key not in seen:
                seen.add(key)
                unique_issues.append(issue)
                
        return unique_issues
        
    def reload_dictionaries(self):
        """重新加载词典"""
        self.dictionary_loader.load_all_dictionaries()
        self._build_dictionaries()
        
    def add_wrong_char(self, error: str, correct: str):
        """添加错字映射"""
        self.wrong_chars_dict[error] = correct
        
    def remove_wrong_char(self, error: str):
        """移除错字映射"""
        if error in self.wrong_chars_dict:
            del self.wrong_chars_dict[error]
            
    def add_confused_word(self, error: str, correct: str, context: str):
        """添加易混淆词"""
        self.confused_words_dict[error] = {
            "correct": correct,
            "context": context
        }
        
    def remove_confused_word(self, error: str):
        """移除易混淆词"""
        if error in self.confused_words_dict:
            del self.confused_words_dict[error]