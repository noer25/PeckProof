#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包应用程序为可执行文件
"""

import sys
import os
import subprocess
from pathlib import Path

def install_pyinstaller():
    """安装PyInstaller"""
    print("安装PyInstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("[OK] PyInstaller安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] PyInstaller安装失败: {e}")
        return False

def package_app():
    """打包应用程序"""
    print("开始打包应用程序...")
    
    # 检查PyInstaller是否安装
    try:
        import PyInstaller
        print(f"[OK] PyInstaller版本: {PyInstaller.__version__}")
    except ImportError:
        print("[ERROR] PyInstaller未安装，正在安装...")
        if not install_pyinstaller():
            return False
    
    # 创建打包命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onedir",
        "--windowed",
        "-y",
        "--name", "PeckProof",
        "--icon", "PeckProof.ico",
        "--add-data", "dict;dict",
        "--add-data", "resources;resources",
        "--add-data", "PeckProof.ico;.",
        "--collect-all", "certifi",
        "--hidden-import", "peckproof",
        "--hidden-import", "peckproof.core",
        "--hidden-import", "peckproof.core.config",
        "--hidden-import", "peckproof.core.dictionary",
        "--hidden-import", "peckproof.core.offline_checker",
        "--hidden-import", "peckproof.core.ai_checker",
        "--hidden-import", "peckproof.core.checker",
        "--hidden-import", "peckproof.core.app_controller",
        "--hidden-import", "peckproof.ui",
        "--hidden-import", "peckproof.ui.main_window",
        "--hidden-import", "peckproof.ui.settings_dialog",
        "--hidden-import", "peckproof.ui.progress_dialog",
        "--hidden-import", "peckproof.utils",
        "--hidden-import", "peckproof.utils.encryption",
        "--hidden-import", "peckproof.utils.report",
        "--hidden-import", "peckproof.resources",
        "--hidden-import", "peckproof.resources.default_dict",
        "main.py"
    ]
    
    # 检查图标文件
    icon_path = Path("resources/icon.ico")
    if icon_path.exists():
        cmd.extend(["--icon", str(icon_path)])
    
    print(f"执行命令: {' '.join(cmd)}")
    
    try:
        # 执行打包命令
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("[OK] 应用程序打包成功")
            print(f"输出目录: {Path('dist').absolute()}")
            
            # 列出生成的文件
            dist_dir = Path("dist")
            if dist_dir.exists():
                print("\n生成的文件:")
                for file in dist_dir.iterdir():
                    print(f"  - {file.name} ({file.stat().st_size / 1024 / 1024:.2f} MB)")
            
            return True
        else:
            print(f"[ERROR] 打包失败")
            print(f"错误输出: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 打包过程中发生错误: {e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("啄文（PeckProof）应用程序打包工具")
    print("=" * 50)
    
    # 检查当前目录
    if not Path("main.py").exists():
        print("[ERROR] 请在啄文（PeckProof）项目根目录运行此脚本")
        return False
    
    # 打包应用程序
    if package_app():
        print("\n" + "=" * 50)
        print("打包完成！")
        print("可执行文件位于 dist 目录中")
        print("=" * 50)
        return True
    else:
        print("\n" + "=" * 50)
        print("打包失败！")
        print("=" * 50)
        return False

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)