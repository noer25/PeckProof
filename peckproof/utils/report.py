# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 报告导出模块
生成TXT格式的校验报告
"""

import datetime
from typing import List, Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class ReportGenerator:
    """报告生成器"""
    
    def __init__(self):
        self.report_template = """========================================
文本校验报告
生成时间：{timestamp}
检查模式：{mode}
总问题数：{issue_count}
----------------------------------------
{issues_text}
========================================"""
        
        self.issue_template = """[{id}] {type}
原文片段：{original}
建议：{suggestion}
说明：{reason}
位置：第 {start}-{end} 字符
----------------------------------------"""
        
    def generate_report(self, text: str, issues: List[Dict[str, Any]], 
                       mode: str = "offline") -> str:
        """
        生成校验报告
        
        Args:
            text: 原始文本
            issues: 问题列表
            mode: 检查模式
            
        Returns:
            报告内容
        """
        # 获取当前时间
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 转换模式名称
        mode_name = "离线模式" if mode == "offline" else "AI模式"
        
        # 生成问题文本
        issues_text = ""
        for i, issue in enumerate(issues, 1):
            issue_text = self.issue_template.format(
                id=i,
                type=issue.get("type", "未知"),
                original=issue.get("original", ""),
                suggestion=issue.get("suggestion", ""),
                reason=issue.get("reason", ""),
                start=issue.get("start", 0) + 1,  # 转换为1-based
                end=issue.get("end", 0)
            )
            issues_text += issue_text + "\n"
            
        # 生成完整报告
        report = self.report_template.format(
            timestamp=timestamp,
            mode=mode_name,
            issue_count=len(issues),
            issues_text=issues_text.strip()
        )
        
        return report
        
    def save_report(self, report: str, file_path: Path) -> bool:
        """
        保存报告到文件
        
        Args:
            report: 报告内容
            file_path: 文件路径
            
        Returns:
            是否保存成功
        """
        try:
            # 确保目录存在
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 保存文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(report)
                
            logger.info(f"报告已保存到: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"保存报告失败: {e}")
            return False
            
    def export_report(self, text: str, issues: List[Dict[str, Any]], 
                     mode: str = "offline", file_path: Path = None) -> str:
        """
        导出报告
        
        Args:
            text: 原始文本
            issues: 问题列表
            mode: 检查模式
            file_path: 文件路径（可选）
            
        Returns:
            报告内容
        """
        report = self.generate_report(text, issues, mode)
        
        if file_path:
            self.save_report(report, file_path)
            
        return report