# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 进度条弹窗
显示AI检查进度，让用户知道程序正在运行
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QProgressBar, QPushButton, QApplication
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont


class ProgressDialog(QDialog):
    """进度条弹窗"""
    
    # 信号
    cancel_requested = Signal()
    
    def __init__(self, parent=None, title="正在处理", message="请稍候..."):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.CustomizeWindowHint)
        self.setMinimumWidth(400)
        self.setMinimumHeight(150)
        self.setModal(True)
        
        # 动画计数器
        self._dots_count = 0
        self._current_message = message
        self._base_message = message
        
        self._setup_ui()
        self._setup_timer()
        
    def _setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 25, 30, 25)
        
        # 状态图标和消息
        status_layout = QHBoxLayout()
        
        # 加载动画图标（使用文本模拟）
        self.icon_label = QLabel("  ")
        self.icon_label.setFont(QFont("Segoe UI Emoji", 24))
        self.icon_label.setFixedWidth(50)
        status_layout.addWidget(self.icon_label)
        
        # 消息标签
        self.message_label = QLabel(self._current_message)
        self.message_label.setFont(QFont("Microsoft YaHei", 11))
        self.message_label.setWordWrap(True)
        status_layout.addWidget(self.message_label, 1)
        
        layout.addLayout(status_layout)
        
        # 进度条（不确定模式）
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(0)  # 不确定模式
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        layout.addWidget(self.progress_bar)
        
        # 详细信息标签
        self.detail_label = QLabel("")
        self.detail_label.setFont(QFont("Microsoft YaHei", 9))
        self.detail_label.setStyleSheet("color: #666;")
        self.detail_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.detail_label)
        
        # 取消按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFixedWidth(80)
        self.cancel_button.clicked.connect(self._on_cancel)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
    def _setup_timer(self):
        """设置动画定时器"""
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self._update_animation)
        self.animation_timer.start(500)  # 每500毫秒更新一次
        
    def _update_animation(self):
        """更新加载动画"""
        self._dots_count = (self._dots_count + 1) % 4
        dots = "." * self._dots_count
        self.message_label.setText(f"{self._base_message}{dots}")
        
        # 更新图标动画
        icons = ["  ", "  ", "  ", "  "]
        self.icon_label.setText(icons[self._dots_count % 4])
        
    def set_message(self, message: str):
        """设置主消息"""
        self._base_message = message
        self._dots_count = 0
        
    def set_detail(self, detail: str):
        """设置详细信息"""
        self.detail_label.setText(detail)
        
    def set_progress(self, current: int, total: int, message: str = ""):
        """设置进度"""
        if total > 0:
            self.progress_bar.setMaximum(total)
            self.progress_bar.setValue(current)
            self.progress_bar.setTextVisible(True)
            self.progress_bar.setFormat(f"{current}/{total}")
        
        if message:
            self.set_detail(message)
            
    def _on_cancel(self):
        """取消按钮点击"""
        self.cancel_requested.emit()
        self.reject()
        
    def closeEvent(self, event):
        """关闭事件"""
        self.animation_timer.stop()
        super().closeEvent(event)
        
    def reject(self):
        """拒绝（ESC或关闭）"""
        self.animation_timer.stop()
        super().reject()
        
    def accept(self):
        """接受"""
        self.animation_timer.stop()
        super().accept()


class IndeterminateProgressDialog(QDialog):
    """不确定进度的弹窗（更简单的版本）"""
    
    cancel_requested = Signal()
    
    def __init__(self, parent=None, title="正在处理", message="请稍候..."):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.CustomizeWindowHint)
        self.setMinimumWidth(350)
        self.setMinimumHeight(120)
        self.setModal(True)
        
        self._dots_count = 0
        self._base_message = message
        
        self._setup_ui()
        self._setup_timer()
        
    def _setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 20, 25, 20)
        
        # 消息
        self.message_label = QLabel(self._base_message)
        self.message_label.setFont(QFont("Microsoft YaHei", 11))
        self.message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.message_label)
        
        # 进度条（不确定模式）
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)
        layout.addWidget(self.progress_bar)
        
        # 提示文本
        self.hint_label = QLabel("处理时间取决于文本长度和API响应速度")
        self.hint_label.setFont(QFont("Microsoft YaHei", 9))
        self.hint_label.setStyleSheet("color: #888;")
        self.hint_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.hint_label)
        
        # 取消按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFixedWidth(80)
        self.cancel_button.clicked.connect(self._on_cancel)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
    def _setup_timer(self):
        """设置动画定时器"""
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self._update_animation)
        self.animation_timer.start(500)
        
    def _update_animation(self):
        """更新动画"""
        self._dots_count = (self._dots_count + 1) % 4
        dots = "." * self._dots_count
        self.message_label.setText(f"{self._base_message}{dots}")
        
    def set_message(self, message: str):
        """设置消息"""
        self._base_message = message
        self._dots_count = 0
        
    def set_hint(self, hint: str):
        """设置提示"""
        self.hint_label.setText(hint)
        
    def _on_cancel(self):
        """取消"""
        self.cancel_requested.emit()
        self.reject()
        
    def closeEvent(self, event):
        """关闭事件"""
        self.animation_timer.stop()
        super().closeEvent(event)
        
    def reject(self):
        """拒绝"""
        self.animation_timer.stop()
        super().reject()
        
    def accept(self):
        """接受"""
        self.animation_timer.stop()
        super().accept()
