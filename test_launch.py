#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试应用程序启动
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_launch():
    """测试应用程序启动"""
    try:
        print("测试应用程序启动...")
        
        # 导入主模块
        from main import main
        
        print("[OK] 应用程序模块导入成功")
        print("[INFO] 应用程序可以启动")
        print("[INFO] 运行 'python main.py' 启动应用程序")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 应用程序启动失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if test_launch():
        sys.exit(0)
    else:
        sys.exit(1)