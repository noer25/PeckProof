# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 校验引擎调度器
调度离线检查和AI检查，统一结果格式
"""

from typing import List, Dict, Any, Optional
import logging

from .config import ConfigManager
from .offline_checker import OfflineChecker
from .ai_checker import AIChecker

logger = logging.getLogger(__name__)

class CheckerDispatcher:
    """校验引擎调度器"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.offline_checker = OfflineChecker(config_manager)
        self.ai_checker = AIChecker(config_manager)
        
    def check_text(self, text: str, mode: str = "offline", progress_callback=None) -> List[Dict[str, Any]]:
        """
        检查文本
        
        Args:
            text: 要检查的文本
            mode: 检查模式，"offline" 或 "ai"
            progress_callback: 进度回调函数
            
        Returns:
            问题列表
        """
        if mode == "offline":
            return self.offline_checker.check_text(text)
        elif mode == "ai":
            try:
                return self.ai_checker.check_text(text, progress_callback)
            except Exception as e:
                logger.error(f"AI检查失败: {e}")
                raise
        else:
            raise ValueError(f"不支持的检查模式: {mode}")
            
    def check_text_with_fallback(self, text: str, mode: str = "offline", progress_callback=None) -> tuple:
        """
        检查文本，支持失败回退
        
        Args:
            text: 要检查的文本
            mode: 检查模式
            progress_callback: 进度回调函数
            
        Returns:
            (问题列表, 是否回退到离线模式, 错误信息)
        """
        if mode == "offline":
            issues = self.offline_checker.check_text(text)
            return issues, False, ""
            
        elif mode == "ai":
            try:
                issues = self.ai_checker.check_text(text, progress_callback)
                return issues, False, ""
            except Exception as e:
                logger.error(f"AI检查失败，回退到离线模式: {e}")
                # 回退到离线模式
                issues = self.offline_checker.check_text(text)
                return issues, True, str(e)
        else:
            raise ValueError(f"不支持的检查模式: {mode}")
            
    def reload_dictionaries(self):
        """重新加载词典"""
        self.offline_checker.reload_dictionaries()
        
    def test_ai_connection(self) -> bool:
        """测试AI连接"""
        return self.ai_checker.test_api_connection()