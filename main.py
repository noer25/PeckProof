#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
啄文（PeckProof） - 中文文稿文本校验工具
主入口文件
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 打包后的exe需要设置SSL证书路径，否则HTTPS请求会失败
if getattr(sys, 'frozen', False):
    # PyInstaller打包环境
    import certifi
    os.environ['SSL_CERT_FILE'] = certifi.where()
    os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from peckproof.ui.main_window import MainWindow

def main():
    """主函数"""
    # 创建应用程序实例
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("PeckProof")
    app.setApplicationDisplayName("啄文")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("PeckProof")
    
    # 设置高DPI支持
    app.setAttribute(Qt.AA_EnableHighDpiScaling)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps)
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    # 运行应用程序
    sys.exit(app.exec())

if __name__ == "__main__":
    main()