#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动应用程序测试
"""

import sys
import time
import threading
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def launch_app():
    """启动应用程序"""
    try:
        from main import main
        main()
    except Exception as e:
        print(f"应用程序启动失败: {e}")

def main():
    """主函数"""
    print("启动应用程序测试...")
    print("应用程序将在5秒后自动关闭")
    
    # 启动应用程序线程
    app_thread = threading.Thread(target=launch_app)
    app_thread.daemon = True
    app_thread.start()
    
    # 等待5秒
    time.sleep(5)
    
    print("测试完成")
    sys.exit(0)

if __name__ == "__main__":
    main()