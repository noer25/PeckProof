# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 应用程序控制器
连接UI和核心逻辑
"""

import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from PySide6.QtCore import QObject, Signal, QThread
from PySide6.QtWidgets import QMessageBox

from .config import ConfigManager
from .checker import CheckerDispatcher
from ..utils.encryption import EncryptionManager
from ..utils.report import ReportGenerator
from ..ui.progress_dialog import IndeterminateProgressDialog

logger = logging.getLogger(__name__)

class CheckWorker(QThread):
    """检查工作线程"""
    
    # 信号定义
    check_started = Signal()
    check_finished = Signal(list, bool, str)  # issues, fallback, error_message
    check_progress = Signal(str)  # progress_message
    
    def __init__(self, checker: CheckerDispatcher, text: str, mode: str):
        super().__init__()
        self.checker = checker
        self.text = text
        self.mode = mode
        
    def _progress_callback(self, current: int, total: int, message: str):
        """进度回调（从工作线程调用）"""
        self.check_progress.emit(message)
        
    def run(self):
        """运行检查"""
        try:
            self.check_started.emit()
            self.check_progress.emit("正在检查...")
            
            issues, fallback, error_message = self.checker.check_text_with_fallback(
                self.text, self.mode, self._progress_callback
            )
            
            self.check_finished.emit(issues, fallback, error_message)
            
        except Exception as e:
            logger.error(f"检查线程异常: {e}")
            self.check_finished.emit([], False, str(e))

class AppController(QObject):
    """应用程序控制器"""
    
    # 信号定义
    check_started = Signal()
    check_finished = Signal(list, bool, str)  # issues, fallback, error_message
    check_progress = Signal(str)  # progress_message
    
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        
        # 初始化管理器
        self.config_manager = ConfigManager()
        self.encryption_manager = EncryptionManager()
        self.checker = CheckerDispatcher(self.config_manager)
        self.report_generator = ReportGenerator()
        
        # 工作线程和进度弹窗
        self.check_worker = None
        self.progress_dialog = None
        
        # 连接信号
        self.connect_signals()
        
        # 初始化UI状态
        self.init_ui_state()
        
    def connect_signals(self):
        """连接信号"""
        # 连接主窗口信号
        self.main_window.import_action.triggered.connect(self.import_file)
        self.main_window.clear_action.triggered.connect(self.clear_text)
        self.main_window.check_action.triggered.connect(self.start_check)
        self.main_window.export_action.triggered.connect(self.export_report)
        self.main_window.settings_action.triggered.connect(self.open_settings)
        self.main_window.mode_combo.currentIndexChanged.connect(self.toggle_mode)
        self.main_window.text_input.textChanged.connect(self.update_text_stats)
        self.main_window.issue_table.itemClicked.connect(self.highlight_issue)
        
        # 注意：控制器自身的信号不应连接到自身的处理方法，
        # 否则 on_check_started/on_check_progress 中 emit 自身信号会导致无限递归。
        # 工作线程的信号在 start_check() 中动态连接。
        
    def init_ui_state(self):
        """初始化UI状态"""
        # 检查是否是第一次运行
        if not self.config_manager.is_offline_warning_shown():
            self.show_offline_warning()
            self.config_manager.set_offline_warning_shown(True)
            
        # 初始化词典
        self.init_dictionaries()
        
    def init_dictionaries(self):
        """初始化词典"""
        try:
            # 检查词典目录是否存在
            dict_dir = Path(__file__).parent.parent.parent / "dict"
            if not dict_dir.exists():
                # 创建默认词典
                from .dictionary import DictionaryLoader
                loader = DictionaryLoader(dict_dir)
                loader.create_default_dictionaries()
                
            # 重新加载词典
            self.checker.reload_dictionaries()
            
        except Exception as e:
            logger.error(f"初始化词典失败: {e}")
            QMessageBox.warning(self.main_window, "词典错误", f"加载词典失败: {e}")
            
    def show_offline_warning(self):
        """显示离线模式警告"""
        QMessageBox.information(
            self.main_window, 
            "离线模式提示",
            "当前为离线模式，检查能力有限，可能存在漏报或误报。\n\n"
            "如需更准确的检查，请配置AI模式。"
        )
        
    def import_file(self):
        """导入文件"""
        from PySide6.QtWidgets import QFileDialog
        
        file_path, _ = QFileDialog.getOpenFileName(
            self.main_window, "选择TXT文件", "", "文本文件 (*.txt);;所有文件 (*)"
        )
        
        if file_path:
            try:
                # 尝试不同编码读取文件
                encodings = ['utf-8', 'gb18030', 'gbk', 'utf-16']
                content = None
                
                for encoding in encodings:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read()
                        break
                    except UnicodeDecodeError:
                        continue
                
                if content is None:
                    QMessageBox.warning(self.main_window, "编码错误", "无法识别文件编码，建议另存为UTF-8格式。")
                    return
                
                self.main_window.text_input.setPlainText(content)
                self.main_window.statusBar().showMessage(f"已导入文件: {Path(file_path).name}", 3000)
                
            except Exception as e:
                QMessageBox.critical(self.main_window, "导入错误", f"导入文件时出错: {str(e)}")
                
    def clear_text(self):
        """清空文本"""
        self.main_window.text_input.clear()
        self.main_window.text_display.clear()
        self.main_window.issue_table.setRowCount(0)
        self.main_window.update_issue_count(0)
        
    def start_check(self):
        """开始检查"""
        text = self.main_window.text_input.toPlainText().strip()
        if not text:
            QMessageBox.warning(self.main_window, "提示", "请先输入或导入文本。")
            return
        
        # 获取当前模式
        mode = "ai" if self.main_window.is_ai_mode else "offline"
        
        # AI模式隐私确认
        if mode == "ai":
            reply = QMessageBox.question(
                self.main_window, "隐私确认",
                "AI模式下，文本将发送至第三方服务商进行检查。\n是否继续？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                return
                
        # 禁用检查按钮
        self.main_window.check_action.setEnabled(False)
        
        # AI模式显示进度弹窗
        self.progress_dialog = None
        if mode == "ai":
            text_len = len(text)
            # 估算分块数量（每块3000字符）
            chunk_count = max(1, (text_len + 2999) // 3000)
            
            self.progress_dialog = IndeterminateProgressDialog(
                self.main_window,
                title="AI正在检查",
                message="正在分析文本，请稍候"
            )
            self.progress_dialog.set_hint(
                f"文本长度: {text_len} 字符，预计分 {chunk_count} 块处理"
            )
            self.progress_dialog.cancel_requested.connect(self._cancel_check)
            # 非阻塞显示
            self.progress_dialog.show()
        
        # 创建并启动工作线程
        self.check_worker = CheckWorker(self.checker, text, mode)
        self.check_worker.check_started.connect(self.on_check_started)
        self.check_worker.check_finished.connect(self.on_check_finished)
        self.check_worker.check_progress.connect(self.on_check_progress)
        self.check_worker.start()
        
    def _cancel_check(self):
        """取消检查"""
        if self.check_worker and self.check_worker.isRunning():
            self.check_worker.terminate()
            self.check_worker.wait()
            logger.info("用户取消了AI检查")
            
        if self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None
            
        self.main_window.check_action.setEnabled(True)
        self.main_window.statusBar().showMessage("检查已取消", 3000)
        
    def on_check_started(self):
        """检查开始"""
        self.main_window.statusBar().showMessage("正在检查...", 0)
        
    def on_check_progress(self, message: str):
        """检查进度更新"""
        self.main_window.statusBar().showMessage(message, 0)
        
        # 更新进度弹窗
        if self.progress_dialog:
            self.progress_dialog.set_message(message)
            
    def on_check_finished(self, issues: list, fallback: bool, error_message: str):
        """检查完成"""
        # 关闭进度弹窗
        if self.progress_dialog:
            self.progress_dialog.accept()
            self.progress_dialog = None
        
        # 启用检查按钮
        self.main_window.check_action.setEnabled(True)
        
        # 显示结果
        self.display_results(issues)
        
        # 如果是回退模式，显示提示
        if fallback:
            QMessageBox.warning(
                self.main_window, "AI模式失败",
                f"AI检查失败，已回退到离线模式。\n错误: {error_message}"
            )
            
        # 更新状态栏
        self.main_window.statusBar().showMessage(f"检查完成，发现 {len(issues)} 个问题", 3000)
        
    def on_check_progress(self, message: str):
        """检查进度"""
        self.main_window.statusBar().showMessage(message)
        
    def display_results(self, issues: list):
        """显示检查结果"""
        # 获取原始文本
        text = self.main_window.text_input.toPlainText()
        
        # 在原文展示区显示高亮文本
        self.highlight_text(text, issues)
        
        # 在问题表格中显示问题列表
        self.populate_issue_table(issues)
        
        # 更新问题统计
        self.main_window.update_issue_count(len(issues))
        
    def highlight_text(self, text: str, issues: list):
        """在原文展示区高亮显示问题"""
        # 清空展示区
        self.main_window.text_display.clear()
        
        # 创建高亮格式
        from PySide6.QtGui import QTextCharFormat, QColor, QTextCursor
        
        # 设置文本
        self.main_window.text_display.setPlainText(text)
        
        # 应用高亮
        for issue in issues:
            start = issue.get("start", 0)
            end = issue.get("end", 0)
            issue_type = issue.get("type", "")
            
            # 根据类型选择颜色
            if issue_type == "错字":
                color = QColor("#FFCCCC")  # 红色背景
            elif issue_type == "别字":
                color = QColor("#FFD9B3")  # 橙色背景
            elif issue_type == "病句":
                color = QColor("#FFF2B3")  # 黄色背景
            else:
                continue
                
            # 创建格式
            format = QTextCharFormat()
            format.setBackground(color)
            
            # 应用格式 - 使用文档创建光标
            cursor = QTextCursor(self.main_window.text_display.document())
            cursor.setPosition(start)
            cursor.setPosition(end, QTextCursor.KeepAnchor)
            cursor.mergeCharFormat(format)
            
    def populate_issue_table(self, issues: list):
        """填充问题表格"""
        from PySide6.QtWidgets import QTableWidgetItem
        from PySide6.QtGui import QColor
        
        # 清空表格
        self.main_window.issue_table.setRowCount(0)
        
        # 添加问题到表格
        for i, issue in enumerate(issues):
            row = self.main_window.issue_table.rowCount()
            self.main_window.issue_table.insertRow(row)
            
            # 类型
            type_item = QTableWidgetItem(issue.get("type", ""))
            if issue.get("type") == "错字":
                type_item.setBackground(QColor("#FFCCCC"))
            elif issue.get("type") == "别字":
                type_item.setBackground(QColor("#FFD9B3"))
            elif issue.get("type") == "病句":
                type_item.setBackground(QColor("#FFF2B3"))
            self.main_window.issue_table.setItem(row, 0, type_item)
            
            # 原文片段
            original_item = QTableWidgetItem(issue.get("original", ""))
            self.main_window.issue_table.setItem(row, 1, original_item)
            
            # 建议
            suggestion_item = QTableWidgetItem(issue.get("suggestion", ""))
            self.main_window.issue_table.setItem(row, 2, suggestion_item)
            
            # 说明
            reason_item = QTableWidgetItem(issue.get("reason", ""))
            self.main_window.issue_table.setItem(row, 3, reason_item)
            
    def highlight_issue(self, item):
        """高亮显示问题位置"""
        row = item.row()
        
        # 获取问题数据
        # 注意：这里需要从问题列表中获取，但目前没有保存问题列表
        # 后续可以改进，将问题列表保存在控制器中
        pass
        
    def export_report(self):
        """导出报告"""
        from PySide6.QtWidgets import QFileDialog
        
        # 检查是否有检查结果
        if self.main_window.issue_table.rowCount() == 0:
            QMessageBox.warning(self.main_window, "提示", "没有可导出的检查结果。")
            return
            
        # 获取保存路径
        file_path, _ = QFileDialog.getSaveFileName(
            self.main_window, "导出报告", "", "文本文件 (*.txt)"
        )
        
        if file_path:
            try:
                # 获取原始文本
                text = self.main_window.text_input.toPlainText()
                
                # 获取问题列表（从表格中重建）
                issues = self.get_issues_from_table()
                
                # 获取当前模式
                mode = "ai" if self.main_window.is_ai_mode else "offline"
                
                # 生成并保存报告
                report = self.report_generator.generate_report(text, issues, mode)
                success = self.report_generator.save_report(report, Path(file_path))
                
                if success:
                    QMessageBox.information(self.main_window, "导出成功", f"报告已导出到: {file_path}")
                else:
                    QMessageBox.critical(self.main_window, "导出失败", "保存报告文件失败。")
                    
            except Exception as e:
                QMessageBox.critical(self.main_window, "导出错误", f"导出报告时出错: {str(e)}")
                
    def get_issues_from_table(self) -> list:
        """从表格中获取问题列表"""
        issues = []
        
        for row in range(self.main_window.issue_table.rowCount()):
            issue = {
                "type": self.main_window.issue_table.item(row, 0).text(),
                "original": self.main_window.issue_table.item(row, 1).text(),
                "suggestion": self.main_window.issue_table.item(row, 2).text(),
                "reason": self.main_window.issue_table.item(row, 3).text(),
                "start": 0,  # 需要从高亮中获取，暂时设为0
                "end": 0
            }
            issues.append(issue)
            
        return issues
        
    def open_settings(self):
        """打开设置对话框"""
        from ..ui.settings_dialog import SettingsDialog
        
        dialog = SettingsDialog(self.config_manager, self.main_window)
        if dialog.exec() == SettingsDialog.Accepted:
            # 设置已保存，重新加载词典
            self.checker.reload_dictionaries()
            self.main_window.statusBar().showMessage("设置已保存", 3000)
        
    def toggle_mode(self, index):
        """切换模式"""
        self.main_window.is_ai_mode = (index == 1)
        self.main_window.update_mode_display()
        
    def update_text_stats(self):
        """更新文本统计"""
        text = self.main_window.text_input.toPlainText()
        
        # 计算字符数
        char_count = len(text.replace('\n', '').replace('\r', ''))
        
        # 计算段落数
        paragraphs = [p for p in text.split('\n') if p.strip()]
        paragraph_count = len(paragraphs)
        
        self.main_window.char_count_label.setText(f"字数: {char_count}")
        self.main_window.paragraph_count_label.setText(f"段落: {paragraph_count}")