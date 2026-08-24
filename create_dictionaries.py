#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建默认词典文件
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from peckproof.core.dictionary import DictionaryLoader

def main():
    """创建默认词典"""
    print("正在创建默认词典文件...")
    
    # 创建词典加载器
    loader = DictionaryLoader()
    
    # 创建默认词典
    loader.create_default_dictionaries()
    
    print("默认词典文件创建完成！")
    print(f"词典目录: {loader.dict_dir}")
    
    # 列出创建的文件
    for file_path in loader.dict_dir.glob("*.json"):
        print(f"  - {file_path.name}")

if __name__ == "__main__":
    main()