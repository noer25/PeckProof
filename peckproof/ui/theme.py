# -*- coding: utf-8 -*-
"""
啄文（PeckProof） UI 主题模块
提供现代化、简约的全局样式
"""


class Theme:
    """现代简约主题"""

    # ── 色彩系统 ──────────────────────────────────────────
    # 主色调 - 沉稳蓝灰
    PRIMARY = "#4A6FA5"          # 主色：蓝灰
    PRIMARY_HOVER = "#3D5D8A"    # 主色悬停
    PRIMARY_PRESSED = "#2F4B6F"  # 主色按下

    # 中性色
    BG = "#F8F9FA"               # 页面背景
    BG_CARD = "#FFFFFF"          # 卡片/面板背景
    BG_INPUT = "#FFFFFF"         # 输入框背景
    BG_HEADER = "#FFFFFF"        # 顶栏背景
    BG_SIDEBAR = "#F1F3F5"       # 侧栏/次要区域背景
    BG_HOVER = "#E9ECEF"         # 悬停背景

    # 文字色
    TEXT_PRIMARY = "#212529"     # 主文字
    TEXT_SECONDARY = "#6C757D"   # 次要文字
    TEXT_PLACEHOLDER = "#ADB5BD" # 占位文字
    TEXT_ON_PRIMARY = "#FFFFFF"  # 主色上的文字
    TEXT_LINK = "#4A6FA5"        # 链接文字

    # 边框
    BORDER = "#DEE2E6"           # 默认边框
    BORDER_LIGHT = "#E9ECEF"     # 淡边框
    BORDER_FOCUS = "#4A6FA5"     # 聚焦边框

    # 状态色
    SUCCESS = "#2D9D4E"          # 成功/通过
    SUCCESS_BG = "#E8F5E9"
    WARNING = "#E8A317"          # 警告
    WARNING_BG = "#FFF8E1"
    ERROR = "#D32F2F"            # 错误
    ERROR_BG = "#FFEBEE"

    # 问题高亮色（保持可辨识度）
    HIGHLIGHT_WRONG_CHAR = "#FFCDD2"   # 错字 - 柔红
    HIGHLIGHT_TYPO = "#FFE0B2"         # 别字 - 柔橙
    HIGHLIGHT_GRAMMAR = "#FFF9C4"      # 病句 - 柔黄

    # ── 圆角 ─────────────────────────────────────────────
    RADIUS_S = "4px"
    RADIUS_M = "8px"
    RADIUS_L = "12px"

    # ── 阴影 ─────────────────────────────────────────────
    SHADOW_S = "0 1px 3px rgba(0,0,0,0.06)"
    SHADOW_M = "0 2px 8px rgba(0,0,0,0.08)"
    SHADOW_L = "0 4px 16px rgba(0,0,0,0.10)"

    @classmethod
    def global_stylesheet(cls) -> str:
        """返回全局 QSS 样式表"""
        return f"""
/* ═══════════════════  全局基础  ═══════════════════ */
QWidget {{
    font-family: "Microsoft YaHei UI", "Segoe UI", "PingFang SC", sans-serif;
    font-size: 13px;
    color: {cls.TEXT_PRIMARY};
    background-color: {cls.BG};
}}

QMainWindow {{
    background-color: {cls.BG};
}}

/* ═══════════════════  菜单栏  ═══════════════════ */
QMenuBar {{
    background-color: {cls.BG_HEADER};
    border-bottom: 1px solid {cls.BORDER_LIGHT};
    padding: 2px 4px;
    spacing: 2px;
}}

QMenuBar::item {{
    padding: 6px 12px;
    border-radius: {cls.RADIUS_S};
    background: transparent;
}}

QMenuBar::item:selected {{
    background-color: {cls.BG_HOVER};
}}

QMenuBar::item:pressed {{
    background-color: {cls.BORDER};
}}

QMenu {{
    background-color: {cls.BG_CARD};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    padding: 4px;
}}

QMenu::item {{
    padding: 8px 24px 8px 12px;
    border-radius: {cls.RADIUS_S};
}}

QMenu::item:selected {{
    background-color: {cls.BG_HOVER};
}}

QMenu::separator {{
    height: 1px;
    background-color: {cls.BORDER_LIGHT};
    margin: 4px 8px;
}}

/* ═══════════════════  按钮  ═══════════════════ */
QPushButton {{
    background-color: {cls.BG_CARD};
    color: {cls.TEXT_PRIMARY};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    padding: 8px 20px;
    font-weight: 500;
    outline: none;
}}

QPushButton:hover {{
    background-color: {cls.BG_HOVER};
    border-color: {cls.PRIMARY};
}}

QPushButton:pressed {{
    background-color: {cls.BORDER};
}}

QPushButton:disabled {{
    background-color: {cls.BG};
    color: {cls.TEXT_PLACEHOLDER};
    border-color: {cls.BORDER_LIGHT};
}}

/* 主要按钮 */
QPushButton[cssClass="primary"] {{
    background-color: {cls.PRIMARY};
    color: {cls.TEXT_ON_PRIMARY};
    border: 1px solid {cls.PRIMARY};
}}

QPushButton[cssClass="primary"]:hover {{
    background-color: {cls.PRIMARY_HOVER};
    border-color: {cls.PRIMARY_HOVER};
}}

QPushButton[cssClass="primary"]:pressed {{
    background-color: {cls.PRIMARY_PRESSED};
}}

/* 危险按钮 */
QPushButton[cssClass="danger"] {{
    background-color: transparent;
    color: {cls.ERROR};
    border: 1px solid {cls.ERROR};
}}

QPushButton[cssClass="danger"]:hover {{
    background-color: {cls.ERROR_BG};
}}

/* 成功按钮 */
QPushButton[cssClass="success"] {{
    background-color: {cls.SUCCESS};
    color: {cls.TEXT_ON_PRIMARY};
    border: 1px solid {cls.SUCCESS};
}}

QPushButton[cssClass="success"]:hover {{
    background-color: "#248C42";
}}

/* 菜单栏工具按钮 */
QPushButton[cssClass="toolbar"] {{
    background: transparent;
    border: none;
    border-radius: {cls.RADIUS_S};
    padding: 6px 14px;
    font-size: 13px;
}}

QPushButton[cssClass="toolbar"]:hover {{
    background-color: {cls.BG_HOVER};
}}

/* ═══════════════════  输入框  ═══════════════════ */
QLineEdit, QSpinBox {{
    background-color: {cls.BG_INPUT};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    padding: 8px 12px;
    selection-background-color: {cls.PRIMARY};
    selection-color: {cls.TEXT_ON_PRIMARY};
}}

QLineEdit:focus, QSpinBox:focus {{
    border-color: {cls.PRIMARY};
}}

QLineEdit:disabled {{
    background-color: {cls.BG};
    color: {cls.TEXT_PLACEHOLDER};
}}

QPlainTextEdit, QTextEdit {{
    background-color: {cls.BG_INPUT};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    padding: 8px;
    selection-background-color: {cls.PRIMARY};
    selection-color: {cls.TEXT_ON_PRIMARY};
}}

QPlainTextEdit:focus, QTextEdit:focus {{
    border-color: {cls.PRIMARY};
}}

/* ═══════════════════  下拉框  ═══════════════════ */
QComboBox {{
    background-color: {cls.BG_INPUT};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    padding: 7px 12px;
    min-width: 80px;
}}

QComboBox:hover {{
    border-color: {cls.PRIMARY};
}}

QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 24px;
    border: none;
}}

QComboBox QAbstractItemView {{
    background-color: {cls.BG_CARD};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    padding: 4px;
    outline: none;
}}

QComboBox QAbstractItemView::item {{
    padding: 7px 12px;
    border-radius: {cls.RADIUS_S};
    min-height: 24px;
}}

QComboBox QAbstractItemView::item:selected {{
    background-color: {cls.BG_HOVER};
}}

/* ═══════════════════  表格  ═══════════════════ */
QTableWidget {{
    background-color: {cls.BG_CARD};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    gridline-color: {cls.BORDER_LIGHT};
    selection-background-color: {cls.BG_HOVER};
    selection-color: {cls.TEXT_PRIMARY};
    outline: none;
}}

QTableWidget::item {{
    padding: 6px 10px;
    border-bottom: 1px solid {cls.BORDER_LIGHT};
}}

QTableWidget::item:selected {{
    background-color: {cls.BG_HOVER};
}}

QHeaderView::section {{
    background-color: {cls.BG};
    color: {cls.TEXT_SECONDARY};
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
    border: none;
    border-bottom: 2px solid {cls.BORDER};
    padding: 10px 10px;
    margin: 0;
}}

QHeaderView::section:hover {{
    background-color: {cls.BG_HOVER};
}}

/* ═══════════════════  分组框  ═══════════════════ */
QGroupBox {{
    background-color: {cls.BG_CARD};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
    margin-top: 16px;
    padding: 20px 16px 16px 16px;
    font-weight: 600;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 16px;
    top: 2px;
    padding: 0 6px;
    color: {cls.TEXT_PRIMARY};
    background-color: {cls.BG_CARD};
}}

/* ═══════════════════  复选框  ═══════════════════ */
QCheckBox {{
    spacing: 8px;
    color: {cls.TEXT_PRIMARY};
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 2px solid {cls.BORDER};
    border-radius: 4px;
    background-color: {cls.BG_INPUT};
}}

QCheckBox::indicator:hover {{
    border-color: {cls.PRIMARY};
}}

QCheckBox::indicator:checked {{
    background-color: {cls.PRIMARY};
    border-color: {cls.PRIMARY};
}}

QCheckBox::indicator:disabled {{
    background-color: {cls.BG};
    border-color: {cls.BORDER_LIGHT};
}}

/* ═══════════════════  标签页  ═══════════════════ */
QTabWidget::pane {{
    background-color: {cls.BG_CARD};
    border: 1px solid {cls.BORDER};
    border-top: none;
    border-radius: 0 0 {cls.RADIUS_M} {cls.RADIUS_M};
}}

QTabBar {{
    background: transparent;
}}

QTabBar::tab {{
    background-color: {cls.BG};
    color: {cls.TEXT_SECONDARY};
    border: 1px solid {cls.BORDER};
    border-bottom: none;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: {cls.RADIUS_M};
    border-top-right-radius: {cls.RADIUS_M};
    font-weight: 500;
}}

QTabBar::tab:hover {{
    color: {cls.TEXT_PRIMARY};
    background-color: {cls.BG_HOVER};
}}

QTabBar::tab:selected {{
    background-color: {cls.BG_CARD};
    color: {cls.PRIMARY};
    font-weight: 600;
    border-bottom: 2px solid {cls.PRIMARY};
}}

/* ═══════════════════  状态栏  ═══════════════════ */
QStatusBar {{
    background-color: {cls.BG_HEADER};
    border-top: 1px solid {cls.BORDER_LIGHT};
    color: {cls.TEXT_SECONDARY};
    font-size: 12px;
    padding: 2px 8px;
}}

QStatusBar::item {{
    border: none;
}}

QStatusBar QLabel {{
    color: {cls.TEXT_SECONDARY};
    font-size: 12px;
    padding: 0 4px;
}}

/* ═══════════════════  滚动条  ═══════════════════ */
QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background-color: {cls.BORDER};
    border-radius: 4px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {cls.TEXT_PLACEHOLDER};
}}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {{
    background: transparent;
    height: 0px;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 8px;
    margin: 0;
}}

QScrollBar::handle:horizontal {{
    background-color: {cls.BORDER};
    border-radius: 4px;
    min-width: 30px;
}}

QScrollBar::handle:horizontal:hover {{
    background-color: {cls.TEXT_PLACEHOLDER};
}}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {{
    background: transparent;
    width: 0px;
}}

/* ═══════════════════  拆分器  ═══════════════════ */
QSplitter::handle {{
    background-color: {cls.BORDER_LIGHT};
}}

QSplitter::handle:horizontal {{
    width: 1px;
}}

QSplitter::handle:vertical {{
    height: 1px;
}}

QSplitter::handle:hover {{
    background-color: {cls.PRIMARY};
}}

/* ═══════════════════  标签  ═══════════════════ */
QLabel {{
    color: {cls.TEXT_PRIMARY};
    background: transparent;
}}

QLabel[cssClass="secondary"] {{
    color: {cls.TEXT_SECONDARY};
}}

QLabel[cssClass="link"] {{
    color: {cls.TEXT_LINK};
}}

/* ═══════════════════  工具提示  ═══════════════════ */
QToolTip {{
    background-color: {cls.TEXT_PRIMARY};
    color: {cls.TEXT_ON_PRIMARY};
    border: none;
    border-radius: {cls.RADIUS_S};
    padding: 6px 10px;
    font-size: 12px;
}}

/* ═══════════════════  对话框按钮盒  ═══════════════════ */
QDialogButtonBox QPushButton {{
    min-width: 80px;
}}

/* ═══════════════════  卡片容器  ═══════════════════ */
QFrame[cssClass="card"] {{
    background-color: {cls.BG_CARD};
    border: 1px solid {cls.BORDER};
    border-radius: {cls.RADIUS_M};
}}
"""
