#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终功能测试
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """主函数"""
    print("=" * 50)
    print("啄文（PeckProof）最终功能测试")
    print("=" * 50)
    
    try:
        # 测试所有模块
        print("\n1. 测试模块导入...")
        
        from peckproof.core.config import ConfigManager
        print("   [OK] 配置管理器")
        
        from peckproof.core.dictionary import DictionaryLoader
        print("   [OK] 词典加载器")
        
        from peckproof.core.offline_checker import OfflineChecker
        print("   [OK] 离线检查器")
        
        from peckproof.core.ai_checker import AIChecker
        print("   [OK] AI检查器")
        
        from peckproof.core.checker import CheckerDispatcher
        print("   [OK] 校验引擎调度器")
        
        from peckproof.ui.main_window import MainWindow
        print("   [OK] 主窗口")
        
        from peckproof.ui.settings_dialog import SettingsDialog
        print("   [OK] 设置对话框")
        
        from peckproof.utils.encryption import EncryptionManager
        print("   [OK] 加密管理器")
        
        from peckproof.utils.report import ReportGenerator
        print("   [OK] 报告生成器")
        
        # 测试基本功能
        print("\n2. 测试基本功能...")
        
        config = ConfigManager()
        checker = OfflineChecker(config)
        
        test_text = "按装软件，他带了一本书。"
        issues = checker.check_text(test_text)
        
        print(f"   [OK] 文本检查完成，发现 {len(issues)} 个问题")
        
        for issue in issues:
            print(f"        - {issue['type']}: {issue['original']} -> {issue['suggestion']}")
        
        # 测试加密功能
        print("\n3. 测试加密功能...")
        
        encryption = EncryptionManager()
        test_data = "test_api_key_12345"
        encrypted = encryption.encrypt(test_data)
        decrypted = encryption.decrypt(encrypted)
        
        if decrypted == test_data:
            print("   [OK] 加密/解密测试通过")
        else:
            print("   [ERROR] 加密/解密测试失败")
            return False
        
        # 测试报告生成
        print("\n4. 测试报告生成...")
        
        report_gen = ReportGenerator()
        report = report_gen.generate_report(test_text, issues, "offline")
        
        if report and len(report) > 0:
            print("   [OK] 报告生成成功")
        else:
            print("   [ERROR] 报告生成失败")
            return False
        
        print("\n" + "=" * 50)
        print("所有测试通过！")
        print("=" * 50)
        
        print("\n项目状态:")
        print("  - 离线模式: 可用")
        print("  - AI模式: 需要配置API")
        print("  - 可执行文件: dist/PeckProof.exe")
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)