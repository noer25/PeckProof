#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试离线检查器功能
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from peckproof.core.config import ConfigManager
from peckproof.core.offline_checker import OfflineChecker

def test_offline_checker():
    """测试离线检查器"""
    print("测试离线检查器功能...")
    
    # 创建配置管理器
    config = ConfigManager()
    
    # 创建离线检查器
    checker = OfflineChecker(config)
    
    # 测试用例
    test_cases = [
        {
            "text": "按装软件，他带了一本书。",
            "expected": ["按装", "带"]
        },
        {
            "text": "他的成绩很好，但是他的态度有问题。",
            "expected": []
        },
        {
            "text": "大约100人左右参加了会议。",
            "expected": ["大约100人左右"]
        },
        {
            "text": "通过学习使我提高了成绩。",
            "expected": ["通过学习使"]
        },
        {
            "text": "我们要防止类似事件不再发生。",
            "expected": ["防止类似事件不再"]
        }
    ]
    
    print("\n测试用例:")
    print("-" * 50)
    
    all_passed = True
    for i, test_case in enumerate(test_cases, 1):
        text = test_case["text"]
        expected = test_case["expected"]
        
        # 执行检查
        issues = checker.check_text(text)
        found = [issue["original"] for issue in issues]
        
        # 检查结果
        passed = True
        for exp in expected:
            if exp not in found:
                passed = False
                break
                
        if passed:
            print(f"[PASS] 测试用例 {i}: {text}")
        else:
            print(f"[FAIL] 测试用例 {i}: {text}")
            print(f"  期望找到: {expected}")
            print(f"  实际找到: {found}")
            all_passed = False
            
        # 显示详细信息
        if issues:
            print(f"  发现 {len(issues)} 个问题:")
            for issue in issues:
                print(f"    - {issue['type']}: {issue['original']} -> {issue['suggestion']}")
        else:
            print(f"  未发现问题")
            
    print("-" * 50)
    
    if all_passed:
        print("\n[PASS] 所有测试用例通过！")
        return True
    else:
        print("\n[FAIL] 部分测试用例失败！")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("啄文（PeckProof）离线检查器测试")
    print("=" * 50)
    
    if test_offline_checker():
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()