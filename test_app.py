#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试应用程序是否能正常启动
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """测试导入"""
    try:
        print("测试导入模块...")
        
        # 测试配置管理器
        from peckproof.core.config import ConfigManager
        config = ConfigManager()
        print("[OK] 配置管理器导入成功")
        
        # 测试词典加载器
        from peckproof.core.dictionary import DictionaryLoader
        loader = DictionaryLoader()
        print("[OK] 词典加载器导入成功")
        
        # 测试离线检查器
        from peckproof.core.offline_checker import OfflineChecker
        checker = OfflineChecker(config)
        print("[OK] 离线检查器导入成功")
        
        # 测试AI检查器
        from peckproof.core.ai_checker import AIChecker
        ai_checker = AIChecker(config)
        print("[OK] AI检查器导入成功")
        
        # 测试校验引擎调度器
        from peckproof.core.checker import CheckerDispatcher
        dispatcher = CheckerDispatcher(config)
        print("[OK] 校验引擎调度器导入成功")
        
        # 测试加密管理器
        from peckproof.utils.encryption import EncryptionManager
        encryption = EncryptionManager()
        print("[OK] 加密管理器导入成功")
        
        # 测试报告生成器
        from peckproof.utils.report import ReportGenerator
        report = ReportGenerator()
        print("[OK] 报告生成器导入成功")
        
        # 测试主窗口
        from peckproof.ui.main_window import MainWindow
        print("[OK] 主窗口导入成功")
        
        # 测试设置对话框
        from peckproof.ui.settings_dialog import SettingsDialog
        print("[OK] 设置对话框导入成功")
        
        print("\n所有模块导入成功！")
        return True
        
    except Exception as e:
        print(f"[ERROR] 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_basic_functionality():
    """测试基本功能"""
    try:
        print("\n测试基本功能...")
        
        from peckproof.core.config import ConfigManager
        from peckproof.core.offline_checker import OfflineChecker
        
        # 创建配置管理器
        config = ConfigManager()
        print("[OK] 配置管理器创建成功")
        
        # 创建离线检查器
        checker = OfflineChecker(config)
        print("[OK] 离线检查器创建成功")
        
        # 测试检查文本
        test_text = "按装软件，他带了一本书。"
        issues = checker.check_text(test_text)
        print(f"[OK] 文本检查成功，发现 {len(issues)} 个问题")
        
        for issue in issues:
            print(f"  - {issue['type']}: {issue['original']} -> {issue['suggestion']}")
            
        return True
        
    except Exception as e:
        print(f"[ERROR] 功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("啄文（PeckProof）应用程序测试")
    print("=" * 50)
    
    # 测试导入
    if not test_imports():
        sys.exit(1)
        
    # 测试基本功能
    if not test_basic_functionality():
        sys.exit(1)
        
    print("\n" + "=" * 50)
    print("所有测试通过！应用程序可以正常启动。")
    print("=" * 50)

if __name__ == "__main__":
    main()