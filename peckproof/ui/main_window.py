# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 主窗口模块
"""

import sys
from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QSplitter, QTextEdit, QTableWidget, QTableWidgetItem,
    QToolBar, QStatusBar, QLabel, QPushButton, QComboBox,
    QMessageBox, QFileDialog, QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QIcon, QColor, QTextCharFormat, QTextCursor

from .settings_dialog import SettingsDialog

class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.setup_ui_connections()
        
        # 初始化控制器（延迟导入避免循环依赖）
        from ..core.app_controller import AppController
        self.controller = AppController(self)
        
        # 加载工具栏预设列表（需要在控制器初始化后）
        self.load_toolbar_presets()
    
    @staticmethod
    def _get_resource_path(relative_path):
        """获取资源文件路径，兼容开发环境和打包环境"""
        import sys
        if getattr(sys, 'frozen', False):
            # 打包后：资源在 _internal 目录
            base_path = Path(sys.executable).parent / "_internal"
        else:
            # 开发环境：资源在项目根目录
            base_path = Path(__file__).parent.parent.parent
        return base_path / relative_path
        
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("啄文 - PeckProof")
        self.setMinimumSize(1200, 800)
        
        # 设置窗口图标
        icon_path = self._get_resource_path("PeckProof.ico")
        if icon_path.exists():
            from PySide6.QtGui import QIcon
            self.setWindowIcon(QIcon(str(icon_path)))
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建主分割器
        main_splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：文本输入区
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("在此粘贴或输入中文文本...")
        self.text_input.setAcceptRichText(False)
        main_splitter.addWidget(self.text_input)
        
        # 右侧：结果展示区
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # 原文只读展示区
        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setPlaceholderText("校验结果将在此显示...")
        right_layout.addWidget(self.text_display)
        
        # 问题列表
        self.issue_table = QTableWidget()
        self.issue_table.setColumnCount(4)
        self.issue_table.setHorizontalHeaderLabels(["类型", "原文片段", "建议", "说明"])
        self.issue_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.issue_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.issue_table.setSelectionMode(QAbstractItemView.SingleSelection)
        right_layout.addWidget(self.issue_table)
        
        # 右侧分割器
        right_splitter = QSplitter(Qt.Vertical)
        right_splitter.addWidget(self.text_display)
        right_splitter.addWidget(self.issue_table)
        right_splitter.setSizes([400, 200])
        
        right_layout.addWidget(right_splitter)
        main_splitter.addWidget(right_widget)
        
        # 设置分割器比例
        main_splitter.setSizes([400, 800])
        
        # 初始化离线模式提示（位于功能窗口上方）
        self.offline_banner = QLabel("⚠ 离线模式 | 检查能力有限，可能存在漏报或误报")
        self.offline_banner.setStyleSheet("""
            QLabel {
                background-color: #FFF8E1;
                color: #8D6E00;
                font-size: 11px;
                padding: 3px 8px;
                border: 1px solid #F0E68C;
                border-radius: 3px;
            }
        """)
        self.offline_banner.setAlignment(Qt.AlignCenter)
        self.offline_banner.setMaximumHeight(28)
        self.offline_banner.hide()
        main_layout.addWidget(self.offline_banner)
        
        main_layout.addWidget(main_splitter)
        
        # 创建状态栏
        self.create_status_bar()
        
        # 设置默认模式
        self.is_ai_mode = False
        self.update_mode_display()
        
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = self.addToolBar("工具栏")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        
        # 导入文件按钮
        self.import_action = QAction("导入TXT", self)
        self.import_action.setStatusTip("导入TXT文件")
        toolbar.addAction(self.import_action)
        
        toolbar.addSeparator()
        
        # 清空按钮
        self.clear_action = QAction("清空文本", self)
        self.clear_action.setStatusTip("清空输入文本")
        toolbar.addAction(self.clear_action)
        
        toolbar.addSeparator()
        
        # 模式切换
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["离线模式", "AI模式"])
        self.mode_combo.setStatusTip("切换检查模式")
        toolbar.addWidget(self.mode_combo)
        
        toolbar.addSeparator()
        
        # API预设快速切换
        self.preset_label = QLabel("预设:")
        toolbar.addWidget(self.preset_label)
        
        self.toolbar_preset_combo = QComboBox()
        self.toolbar_preset_combo.setMinimumWidth(120)
        self.toolbar_preset_combo.setStatusTip("快速切换API预设")
        self.toolbar_preset_combo.currentIndexChanged.connect(self.on_toolbar_preset_changed)
        toolbar.addWidget(self.toolbar_preset_combo)
        
        toolbar.addSeparator()
        
        # 开始检查按钮
        self.check_action = QAction("开始检查", self)
        self.check_action.setStatusTip("开始文本校验")
        toolbar.addAction(self.check_action)
        
        toolbar.addSeparator()
        
        # 导出报告按钮
        self.export_action = QAction("导出报告", self)
        self.export_action.setStatusTip("导出TXT格式报告")
        toolbar.addAction(self.export_action)
        
        toolbar.addSeparator()
        
        # 设置按钮
        self.settings_action = QAction("设置", self)
        self.settings_action.setStatusTip("打开设置对话框")
        toolbar.addAction(self.settings_action)
        
    def create_status_bar(self):
        """创建状态栏"""
        status_bar = self.statusBar()
        
        # 字数统计
        self.char_count_label = QLabel("字数: 0")
        status_bar.addWidget(self.char_count_label)
        
        # 段落数统计
        self.paragraph_count_label = QLabel("段落: 0")
        status_bar.addWidget(self.paragraph_count_label)
        
        # 问题统计
        self.issue_count_label = QLabel("问题: 0")
        status_bar.addWidget(self.issue_count_label)
        
        # 模式显示
        self.mode_label = QLabel("离线模式")
        status_bar.addPermanentWidget(self.mode_label)
        
    def setup_ui_connections(self):
        """设置UI信号连接（仅用于UI更新，业务逻辑由控制器处理）"""
        # 这些连接由控制器处理，这里可以留空或设置一些UI更新连接
        pass
    
    def load_toolbar_presets(self):
        """加载工具栏预设列表"""
        if not hasattr(self, 'controller') or not self.controller:
            return
        
        self.toolbar_preset_combo.blockSignals(True)
        self.toolbar_preset_combo.clear()
        
        preset_names = self.controller.config_manager.get_preset_list()
        self.toolbar_preset_combo.addItems(preset_names)
        
        # 设置当前激活的预设
        active_idx = self.controller.config_manager.get_active_preset_index()
        if 0 <= active_idx < self.toolbar_preset_combo.count():
            self.toolbar_preset_combo.setCurrentIndex(active_idx)
        
        # 更新预设标签可见性
        self.preset_label.setVisible(self.toolbar_preset_combo.count() > 1)
        self.toolbar_preset_combo.setVisible(self.toolbar_preset_combo.count() > 1)
        
        self.toolbar_preset_combo.blockSignals(False)
    
    def on_toolbar_preset_changed(self, index: int):
        """工具栏预设切换事件"""
        if index < 0 or not hasattr(self, 'controller') or not self.controller:
            return
        
        # 切换预设
        self.controller.config_manager.set_active_preset_index(index)
        
        # 更新状态栏显示
        preset_name = self.toolbar_preset_combo.currentText()
        self.statusBar().showMessage(f"已切换到预设: {preset_name}", 2000)
        
    def update_mode_display(self):
        """更新模式显示"""
        if self.is_ai_mode:
            self.mode_label.setText("AI模式")
            self.offline_banner.hide()
        else:
            self.mode_label.setText("离线模式")
            self.offline_banner.show()
            
    def update_issue_count(self, count):
        """更新问题统计"""
        self.issue_count_label.setText(f"问题: {count}")