# -*- coding: utf-8 -*-
"""
啄文（PeckProof）配置管理模块
处理配置文件、用户词典、API设置等
"""

import json
import os
import sys
import copy
from pathlib import Path
from typing import Dict, Any, Optional
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ConfigManager:
    """配置管理器"""
    
    def __init__(self):
        self.app_name = "PeckProof"
        self.config_dir = self._get_config_dir()
        self.config_file = self.config_dir / "config.json"
        self.user_dict_file = self.config_dir / "user_dict.json"
        self.log_dir = self.config_dir / "logs"
        
        # 默认配置（供预设方法引用）
        self._default_config = {
            "api": {
                "base_url": "https://api.deepseek.com",
                "api_key_encrypted": "",
                "model": "deepseek-v4-flash",
                "timeout": 120,
                "temperature": 0.1,
                "max_tokens": 8192
            },
            "api_presets": {
                "active_index": 0,
                "presets": [
                    {
                        "name": "默认",
                        "base_url": "https://api.deepseek.com",
                        "api_key_encrypted": "",
                        "model": "deepseek-v4-flash",
                        "timeout": 120,
                        "temperature": 0.1,
                        "max_tokens": 8192
                    }
                ]
            },
            "check_types": {
                "wrong_char": True,
                "typo": True,
                "grammar": True
            },
            "offline_warning_shown": False,
            "custom_prompts": {
                "system_prompt": "",
                "user_prompt": "",
                "chunk_user_prompt": ""
            },
            "ui": {
                "font_size": 12,
                "theme": "light"
            }
        }
        
        # 确保目录存在
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载配置
        self.config = self._load_config()
        self.user_dict = self._load_user_dict()
        
    def _get_config_dir(self) -> Path:
        """获取配置目录路径"""
        if sys.platform == "win32":
            # Windows: %APPDATA%/PeckProof
            app_data = os.environ.get('APPDATA')
            if app_data:
                return Path(app_data) / self.app_name
            else:
                # 如果APPDATA不存在，使用用户目录
                return Path.home() / "AppData" / "Roaming" / self.app_name
        elif sys.platform == "darwin":
            # macOS: ~/Library/Application Support/PeckProof
            return Path.home() / "Library" / "Application Support" / self.app_name
        else:
            # Linux: ~/.config/PeckProof
            return Path.home() / ".config" / self.app_name
            
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = copy.deepcopy(self._default_config)
        
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # 合并默认配置和加载的配置
                self._merge_config(default_config, config)
                return default_config
            else:
                # 创建默认配置文件
                self._save_config(default_config)
                return default_config
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return default_config
            
    def _merge_config(self, default: Dict, loaded: Dict):
        """递归合并配置"""
        for key, value in loaded.items():
            if key in default:
                if isinstance(value, dict) and isinstance(default[key], dict):
                    self._merge_config(default[key], value)
                else:
                    default[key] = value
                    
    def _save_config(self, config: Dict[str, Any] = None):
        """保存配置文件"""
        if config is None:
            config = self.config
            
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info("配置文件已保存")
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
            
    def _load_user_dict(self) -> Dict[str, Any]:
        """加载用户词典"""
        default_dict = {
            "ignore_words": [],
            "error_mapping": []
        }
        
        try:
            if self.user_dict_file.exists():
                with open(self.user_dict_file, 'r', encoding='utf-8') as f:
                    user_dict = json.load(f)
                # 合并默认词典
                for key in default_dict:
                    if key not in user_dict:
                        user_dict[key] = default_dict[key]
                return user_dict
            else:
                # 创建默认用户词典
                self._save_user_dict(default_dict)
                return default_dict
        except Exception as e:
            logger.error(f"加载用户词典失败: {e}")
            return default_dict
            
    def _save_user_dict(self, user_dict: Dict[str, Any] = None):
        """保存用户词典"""
        if user_dict is None:
            user_dict = self.user_dict
            
        try:
            with open(self.user_dict_file, 'w', encoding='utf-8') as f:
                json.dump(user_dict, f, ensure_ascii=False, indent=2)
            logger.info("用户词典已保存")
        except Exception as e:
            logger.error(f"保存用户词典失败: {e}")
            
    def get_api_config(self) -> Dict[str, Any]:
        """获取API配置（从当前激活的预设中获取，返回副本避免意外修改）"""
        return copy.deepcopy(self.get_active_preset())
        
    def set_api_config(self, api_config: Dict[str, Any]):
        """设置API配置（更新当前激活的预设）"""
        active_idx = self.get_active_preset_index()
        self.update_preset(active_idx, api_config)
        
    def get_check_types(self) -> Dict[str, bool]:
        """获取检查类型开关"""
        return self.config.get("check_types", {})
        
    def set_check_types(self, check_types: Dict[str, bool]):
        """设置检查类型开关"""
        self.config["check_types"] = check_types
        self._save_config()
        
    # ==================== API预设管理 ====================
    
    def get_api_presets(self) -> Dict[str, Any]:
        """获取所有API预设配置"""
        return self.config.get("api_presets", self._default_config.get("api_presets", {}))
    
    def get_active_preset_index(self) -> int:
        """获取当前激活的预设索引"""
        presets = self.get_api_presets()
        return presets.get("active_index", 0)
    
    def get_active_preset(self) -> Dict[str, Any]:
        """获取当前激活的预设配置（返回副本避免意外修改）"""
        presets = self.get_api_presets()
        active_idx = presets.get("active_index", 0)
        preset_list = presets.get("presets", [])
        if 0 <= active_idx < len(preset_list):
            return copy.deepcopy(preset_list[active_idx])
        elif len(preset_list) > 0:
            return copy.deepcopy(preset_list[0])
        else:
            return {"name": "默认", "base_url": "https://api.deepseek.com", "api_key_encrypted": "", "model": "deepseek-chat", "timeout": 60, "temperature": 0.1, "max_tokens": 16384}
    
    def set_active_preset_index(self, index: int):
        """设置当前激活的预设索引（仅记录索引，不同步到api字段）"""
        if "api_presets" not in self.config:
            self.config["api_presets"] = {"active_index": 0, "presets": [self.get_active_preset()]}
        presets = self.config["api_presets"]
        preset_list = presets.get("presets", [])
        if 0 <= index < len(preset_list):
            presets["active_index"] = index
            self._save_config()
    
    def get_preset_list(self) -> list:
        """获取预设名称列表"""
        presets = self.get_api_presets()
        return [p.get("name", "未命名") for p in presets.get("presets", [])]
    
    def add_preset(self, preset: Dict[str, Any]) -> int:
        """添加新预设，返回新预设的索引"""
        if "api_presets" not in self.config:
            self.config["api_presets"] = {"active_index": 0, "presets": []}
        if "presets" not in self.config["api_presets"]:
            self.config["api_presets"]["presets"] = []
        self.config["api_presets"]["presets"].append(preset)
        self._save_config()
        return len(self.config["api_presets"]["presets"]) - 1
    
    def update_preset(self, index: int, preset: Dict[str, Any]):
        """更新指定索引的预设（仅更新预设，不同步到api字段）"""
        presets = self.get_api_presets()
        preset_list = presets.get("presets", [])
        if 0 <= index < len(preset_list):
            preset_list[index] = preset
            self._save_config()
    
    def rename_preset(self, index: int, new_name: str):
        """重命名指定索引的预设"""
        presets = self.get_api_presets()
        preset_list = presets.get("presets", [])
        if 0 <= index < len(preset_list):
            preset_list[index]["name"] = new_name
            self._save_config()
    
    def delete_preset(self, index: int):
        """删除指定索引的预设"""
        if "api_presets" not in self.config:
            return
        presets = self.config["api_presets"]
        preset_list = presets.get("presets", [])
        if 0 <= index < len(preset_list) and len(preset_list) > 1:
            del preset_list[index]
            # 调整激活索引
            active_idx = presets.get("active_index", 0)
            if active_idx >= len(preset_list):
                active_idx = len(preset_list) - 1
            if active_idx < 0:
                active_idx = 0
            presets["active_index"] = active_idx
            self._save_config()
    
    def save_current_as_preset(self, name: str) -> int:
        """将当前API配置保存为新预设"""
        api = self.get_api_config()
        preset = copy.deepcopy(api)
        preset["name"] = name
        # 移除已解密的api_key字段
        preset.pop("api_key", None)
        return self.add_preset(preset)
    
    def encrypt_api_key(self, api_key: str) -> str:
        """加密API Key"""
        try:
            from ..utils.encryption import EncryptionManager
            encryption_manager = EncryptionManager()
            return encryption_manager.encrypt(api_key)
        except Exception as e:
            logger.error(f"加密API Key失败: {e}")
            raise
    
    def decrypt_api_key(self, encrypted_key: str) -> str:
        """解密API Key"""
        try:
            from ..utils.encryption import EncryptionManager
            encryption_manager = EncryptionManager()
            return encryption_manager.decrypt(encrypted_key)
        except Exception as e:
            logger.error(f"解密API Key失败: {e}")
            raise
    
    def get_custom_prompts(self) -> Dict[str, str]:
        """获取自定义提示词"""
        return self.config.get("custom_prompts", {})
        
    def set_custom_prompts(self, custom_prompts: Dict[str, str]):
        """设置自定义提示词"""
        self.config["custom_prompts"] = custom_prompts
        self._save_config()
        
    def get_ignore_words(self) -> list:
        """获取忽略词列表"""
        return self.user_dict.get("ignore_words", [])
        
    def add_ignore_word(self, word: str):
        """添加忽略词"""
        ignore_words = self.get_ignore_words()
        if word not in ignore_words:
            ignore_words.append(word)
            self.user_dict["ignore_words"] = ignore_words
            self._save_user_dict()
            
    def remove_ignore_word(self, word: str):
        """移除忽略词"""
        ignore_words = self.get_ignore_words()
        if word in ignore_words:
            ignore_words.remove(word)
            self.user_dict["ignore_words"] = ignore_words
            self._save_user_dict()
            
    def get_error_mapping(self) -> list:
        """获取错误映射列表"""
        return self.user_dict.get("error_mapping", [])
        
    def add_error_mapping(self, error: str, correct: str):
        """添加错误映射"""
        error_mapping = self.get_error_mapping()
        # 检查是否已存在
        for mapping in error_mapping:
            if mapping.get("error") == error:
                mapping["correct"] = correct
                self._save_user_dict()
                return
                
        # 添加新映射
        error_mapping.append({"error": error, "correct": correct})
        self.user_dict["error_mapping"] = error_mapping
        self._save_user_dict()
        
    def remove_error_mapping(self, error: str):
        """移除错误映射"""
        error_mapping = self.get_error_mapping()
        error_mapping = [m for m in error_mapping if m.get("error") != error]
        self.user_dict["error_mapping"] = error_mapping
        self._save_user_dict()
        
    def is_offline_warning_shown(self) -> bool:
        """检查是否已显示离线模式警告"""
        return self.config.get("offline_warning_shown", False)
        
    def set_offline_warning_shown(self, shown: bool = True):
        """设置离线模式警告已显示"""
        self.config["offline_warning_shown"] = shown
        self._save_config()
        
    def get_ui_config(self) -> Dict[str, Any]:
        """获取UI配置"""
        return self.config.get("ui", {})
        
    def set_ui_config(self, ui_config: Dict[str, Any]):
        """设置UI配置"""
        self.config["ui"] = ui_config
        self._save_config()