# -*- coding: utf-8 -*-
"""测试设置对话框"""
import sys
from PySide6.QtWidgets import QApplication
from peckproof.ui.main_window import MainWindow
from peckproof.core.app_controller import AppController

app = QApplication.instance() or QApplication(sys.argv)
window = MainWindow()
controller = AppController(window)

# 检查 settings_action
print(f"settings_action exists: {hasattr(window, 'settings_action')}")
print(f"settings_action type: {type(window.settings_action)}")

# 检查信号连接数
count = window.settings_action.receivers("2triggered(bool)")
print(f"triggered signal receivers: {count}")

# 直接测试 open_settings 方法
print("\n直接调用 open_settings...")
try:
    controller.open_settings()
    print("open_settings 调用成功")
except Exception as e:
    print(f"open_settings 调用失败: {e}")
