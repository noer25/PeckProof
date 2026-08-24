# -*- coding: utf-8 -*-
"""
啄文（PeckProof）加密工具模块
处理API Key等敏感信息的加密存储
"""

import os
import sys
import base64
import json
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class EncryptionManager:
    """加密管理器"""
    
    def __init__(self):
        self.key_file = self._get_key_file()
        self.key = self._load_or_generate_key()
        
    def _get_key_file(self) -> Path:
        """获取密钥文件路径"""
        if sys.platform == "win32":
            # Windows: %APPDATA%/PeckProof/secret.key
            app_data = os.environ.get('APPDATA')
            if app_data:
                key_dir = Path(app_data) / "PeckProof"
            else:
                key_dir = Path.home() / "AppData" / "Roaming" / "PeckProof"
        elif sys.platform == "darwin":
            # macOS: ~/Library/Application Support/PeckProof/secret.key
            key_dir = Path.home() / "Library" / "Application Support" / "PeckProof"
        else:
            # Linux: ~/.config/PeckProof/secret.key
            key_dir = Path.home() / ".config" / "PeckProof"
            
        key_dir.mkdir(parents=True, exist_ok=True)
        return key_dir / "secret.key"
        
    def _load_or_generate_key(self) -> bytes:
        """加载或生成密钥"""
        try:
            if self.key_file.exists():
                with open(self.key_file, 'rb') as f:
                    key = f.read()
                if len(key) == 32:  # 256位密钥
                    return key
                    
            # 生成新密钥
            key = os.urandom(32)
            with open(self.key_file, 'wb') as f:
                f.write(key)
                
            # 设置文件权限（仅限Unix系统）
            if sys.platform != "win32":
                os.chmod(self.key_file, 0o600)
                
            logger.info("已生成新的加密密钥")
            return key
            
        except Exception as e:
            logger.error(f"加载或生成密钥失败: {e}")
            # 使用随机密钥（每次运行都会不同）
            return os.urandom(32)
            
    def encrypt(self, text: str) -> str:
        """加密文本"""
        try:
            from cryptography.fernet import Fernet
            import hashlib
            
            # 使用SHA-256哈希生成Fernet密钥
            key_hash = hashlib.sha256(self.key).digest()
            fernet_key = base64.urlsafe_b64encode(key_hash)
            fernet = Fernet(fernet_key)
            
            # 加密文本
            encrypted = fernet.encrypt(text.encode('utf-8'))
            return base64.urlsafe_b64encode(encrypted).decode('utf-8')
            
        except ImportError:
            logger.warning("cryptography库未安装，使用简单编码")
            # 简单编码（不安全，仅作为后备）
            encoded = base64.b64encode(text.encode('utf-8')).decode('utf-8')
            return f"simple:{encoded}"
        except Exception as e:
            logger.error(f"加密失败: {e}")
            raise
            
    def decrypt(self, encrypted_text: str) -> str:
        """解密文本"""
        try:
            # 检查是否是简单编码
            if encrypted_text.startswith("simple:"):
                encoded = encrypted_text[7:]
                return base64.b64decode(encoded.encode('utf-8')).decode('utf-8')
                
            from cryptography.fernet import Fernet
            import hashlib
            
            # 使用SHA-256哈希生成Fernet密钥
            key_hash = hashlib.sha256(self.key).digest()
            fernet_key = base64.urlsafe_b64encode(key_hash)
            fernet = Fernet(fernet_key)
            
            # 解密文本
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_text.encode('utf-8'))
            decrypted = fernet.decrypt(encrypted_bytes)
            return decrypted.decode('utf-8')
            
        except ImportError:
            logger.warning("cryptography库未安装，使用简单解码")
            # 简单解码
            if encrypted_text.startswith("simple:"):
                encoded = encrypted_text[7:]
                return base64.b64decode(encoded.encode('utf-8')).decode('utf-8')
            else:
                raise ValueError("无法解密，cryptography库未安装")
        except Exception as e:
            logger.error(f"解密失败: {e}")
            raise
            
    def is_encrypted(self, text: str) -> bool:
        """检查文本是否已加密"""
        try:
            # 尝试解密
            self.decrypt(text)
            return True
        except:
            return False