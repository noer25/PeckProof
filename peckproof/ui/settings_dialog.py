# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 设置对话框模块
管理用户词典、API设置、检查类型等
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QCheckBox, QComboBox, QSpinBox, QDoubleSpinBox, QGroupBox,
    QMessageBox, QFileDialog, QFormLayout, QScrollArea, QTextEdit
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont

class SettingsDialog(QDialog):
    """设置对话框"""
    
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.init_ui()
        self.load_settings()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("设置")
        self.setMinimumSize(600, 500)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)
        
        # 创建各个标签页
        self.create_general_tab()
        self.create_api_tab()
        self.create_dictionary_tab()
        self.create_prompts_tab()
        
        # 按钮布局
        button_layout = QHBoxLayout()
        
        # 保存按钮
        self.save_button = QPushButton("保存")
        self.save_button.clicked.connect(self.save_settings)
        button_layout.addWidget(self.save_button)
        
        # 取消按钮
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)
        
        # 重置按钮
        self.reset_button = QPushButton("重置为默认")
        self.reset_button.clicked.connect(self.reset_settings)
        button_layout.addWidget(self.reset_button)
        
        main_layout.addLayout(button_layout)
        
    def create_general_tab(self):
        """创建常规设置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 检查类型组
        check_group = QGroupBox("检查类型")
        check_layout = QVBoxLayout()
        
        self.wrong_char_checkbox = QCheckBox("检查错字")
        self.wrong_char_checkbox.setChecked(True)
        check_layout.addWidget(self.wrong_char_checkbox)
        
        self.typo_checkbox = QCheckBox("检查别字")
        self.typo_checkbox.setChecked(True)
        check_layout.addWidget(self.typo_checkbox)
        
        self.grammar_checkbox = QCheckBox("检查病句")
        self.grammar_checkbox.setChecked(True)
        check_layout.addWidget(self.grammar_checkbox)
        
        check_group.setLayout(check_layout)
        layout.addWidget(check_group)
        
        # UI设置组
        ui_group = QGroupBox("界面设置")
        ui_layout = QFormLayout()
        
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 24)
        self.font_size_spin.setValue(12)
        ui_layout.addRow("字体大小:", self.font_size_spin)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["浅色", "深色"])
        ui_layout.addRow("主题:", self.theme_combo)
        
        ui_group.setLayout(ui_layout)
        layout.addWidget(ui_group)
        
        # 添加弹性空间
        layout.addStretch()
        
        self.tab_widget.addTab(tab, "常规")
        
    def create_api_tab(self):
        """创建API设置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # ===== 预设管理组 =====
        preset_group = QGroupBox("API预设")
        preset_main_layout = QVBoxLayout()
        
        # 预设选择行
        preset_select_layout = QHBoxLayout()
        preset_select_layout.addWidget(QLabel("当前预设:"))
        
        self.preset_combo = QComboBox()
        self.preset_combo.setMinimumWidth(200)
        self.preset_combo.currentIndexChanged.connect(self.on_preset_changed)
        preset_select_layout.addWidget(self.preset_combo, 1)
        
        self.add_preset_btn = QPushButton("新建")
        self.add_preset_btn.setToolTip("将当前API配置保存为新预设")
        self.add_preset_btn.clicked.connect(self.add_preset)
        preset_select_layout.addWidget(self.add_preset_btn)
        
        self.rename_preset_btn = QPushButton("重命名")
        self.rename_preset_btn.clicked.connect(self.rename_preset)
        preset_select_layout.addWidget(self.rename_preset_btn)
        
        self.delete_preset_btn = QPushButton("删除")
        self.delete_preset_btn.setToolTip("删除当前预设（至少保留一个）")
        self.delete_preset_btn.clicked.connect(self.delete_preset)
        preset_select_layout.addWidget(self.delete_preset_btn)
        
        preset_main_layout.addLayout(preset_select_layout)
        
        # 预设提示
        preset_hint = QLabel("提示：选择不同预设可快速切换API配置。修改下方配置后点击\"保存\"会更新当前预设。")
        preset_hint.setStyleSheet("color: #666; font-style: italic;")
        preset_hint.setWordWrap(True)
        preset_main_layout.addWidget(preset_hint)
        
        preset_group.setLayout(preset_main_layout)
        layout.addWidget(preset_group)
        
        # ===== API配置组 =====
        api_group = QGroupBox("API配置")
        api_layout = QFormLayout()
        
        self.base_url_edit = QLineEdit()
        self.base_url_edit.setPlaceholderText("https://api.deepseek.com")
        api_layout.addRow("Base URL:", self.base_url_edit)
        
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.Password)
        self.api_key_edit.setPlaceholderText("输入API Key")
        api_layout.addRow("API Key:", self.api_key_edit)
        
        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.addItems([
            "deepseek-v4-flash",
            "deepseek-v4-pro",
            "mimo-v2.5-pro",
            "gpt-4o",
            "gpt-4o-mini",
            "claude-3-5-sonnet"
        ])
        api_layout.addRow("模型:", self.model_combo)
        
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 300)
        self.timeout_spin.setValue(120)
        self.timeout_spin.setSuffix(" 秒")
        api_layout.addRow("超时时间:", self.timeout_spin)
        
        self.temp_spin = QDoubleSpinBox()
        self.temp_spin.setRange(0.0, 2.0)
        self.temp_spin.setValue(0.1)
        self.temp_spin.setSingleStep(0.1)
        api_layout.addRow("Temperature:", self.temp_spin)
        
        self.max_tokens_spin = QSpinBox()
        self.max_tokens_spin.setRange(100, 65536)
        self.max_tokens_spin.setValue(16384)
        api_layout.addRow("最大Token:", self.max_tokens_spin)
        
        api_group.setLayout(api_layout)
        layout.addWidget(api_group)
        
        # 测试连接按钮
        test_layout = QHBoxLayout()
        self.test_button = QPushButton("测试连接")
        self.test_button.clicked.connect(self.test_api_connection)
        test_layout.addWidget(self.test_button)
        test_layout.addStretch()
        layout.addLayout(test_layout)
        
        # 添加弹性空间
        layout.addStretch()
        
        self.tab_widget.addTab(tab, "API设置")
        
    def create_dictionary_tab(self):
        """创建词典管理标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 忽略词组
        ignore_group = QGroupBox("忽略词/白名单")
        ignore_layout = QVBoxLayout()
        
        # 忽略词列表
        self.ignore_list = QListWidget()
        ignore_layout.addWidget(self.ignore_list)
        
        # 忽略词操作按钮
        ignore_button_layout = QHBoxLayout()
        
        self.add_ignore_button = QPushButton("添加")
        self.add_ignore_button.clicked.connect(self.add_ignore_word)
        ignore_button_layout.addWidget(self.add_ignore_button)
        
        self.remove_ignore_button = QPushButton("删除")
        self.remove_ignore_button.clicked.connect(self.remove_ignore_word)
        ignore_button_layout.addWidget(self.remove_ignore_button)
        
        self.import_ignore_button = QPushButton("导入")
        self.import_ignore_button.clicked.connect(self.import_ignore_words)
        ignore_button_layout.addWidget(self.import_ignore_button)
        
        ignore_layout.addLayout(ignore_button_layout)
        ignore_group.setLayout(ignore_layout)
        layout.addWidget(ignore_group)
        
        # 错误映射组
        mapping_group = QGroupBox("错误→正确映射")
        mapping_layout = QVBoxLayout()
        
        # 错误映射列表
        self.mapping_list = QListWidget()
        mapping_layout.addWidget(self.mapping_list)
        
        # 错误映射操作按钮
        mapping_button_layout = QHBoxLayout()
        
        self.add_mapping_button = QPushButton("添加")
        self.add_mapping_button.clicked.connect(self.add_error_mapping)
        mapping_button_layout.addWidget(self.add_mapping_button)
        
        self.remove_mapping_button = QPushButton("删除")
        self.remove_mapping_button.clicked.connect(self.remove_error_mapping)
        mapping_button_layout.addWidget(self.remove_mapping_button)
        
        self.import_mapping_button = QPushButton("导入")
        self.import_mapping_button.clicked.connect(self.import_error_mappings)
        mapping_button_layout.addWidget(self.import_mapping_button)
        
        mapping_layout.addLayout(mapping_button_layout)
        mapping_group.setLayout(mapping_layout)
        layout.addWidget(mapping_group)
        
        self.tab_widget.addTab(tab, "词典管理")
        
    def create_prompts_tab(self):
        """创建提示词自定义标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 系统提示词组
        system_group = QGroupBox("系统提示词（System Prompt）")
        system_layout = QVBoxLayout()
        
        system_hint = QLabel("提示：留空将使用默认系统提示词，修改后会影响AI检查的整体指导方针。")
        system_hint.setStyleSheet("color: #666; font-style: italic;")
        system_hint.setWordWrap(True)
        system_layout.addWidget(system_hint)
        
        self.system_prompt_edit = QTextEdit()
        self.system_prompt_edit.setPlaceholderText("留空使用默认系统提示词")
        self.system_prompt_edit.setMinimumHeight(120)
        self.system_prompt_edit.setMaximumHeight(200)
        system_layout.addWidget(self.system_prompt_edit)
        
        system_reset_btn = QPushButton("恢复默认")
        system_reset_btn.clicked.connect(lambda: self.reset_prompt("system"))
        system_layout.addWidget(system_reset_btn)
        
        system_group.setLayout(system_layout)
        layout.addWidget(system_group)
        
        # 用户提示词组
        user_group = QGroupBox("用户提示词（User Prompt）")
        user_layout = QVBoxLayout()
        
        user_hint = QLabel("可用变量：{text} - 待检查文本。留空将使用默认用户提示词。")
        user_hint.setStyleSheet("color: #666; font-style: italic;")
        user_hint.setWordWrap(True)
        user_layout.addWidget(user_hint)
        
        self.user_prompt_edit = QTextEdit()
        self.user_prompt_edit.setPlaceholderText("留空使用默认用户提示词")
        self.user_prompt_edit.setMinimumHeight(80)
        self.user_prompt_edit.setMaximumHeight(150)
        user_layout.addWidget(self.user_prompt_edit)
        
        user_reset_btn = QPushButton("恢复默认")
        user_reset_btn.clicked.connect(lambda: self.reset_prompt("user"))
        user_layout.addWidget(user_reset_btn)
        
        user_group.setLayout(user_layout)
        layout.addWidget(user_group)
        
        # 分块用户提示词组
        chunk_group = QGroupBox("分块用户提示词（Chunk User Prompt）")
        chunk_layout = QVBoxLayout()
        
        chunk_hint = QLabel("可用变量：{text} - 当前文本块。留空将使用默认分块提示词。")
        chunk_hint.setStyleSheet("color: #666; font-style: italic;")
        chunk_hint.setWordWrap(True)
        chunk_layout.addWidget(chunk_hint)
        
        self.chunk_prompt_edit = QTextEdit()
        self.chunk_prompt_edit.setPlaceholderText("留空使用默认分块提示词")
        self.chunk_prompt_edit.setMinimumHeight(80)
        self.chunk_prompt_edit.setMaximumHeight(150)
        chunk_layout.addWidget(self.chunk_prompt_edit)
        
        chunk_reset_btn = QPushButton("恢复默认")
        chunk_reset_btn.clicked.connect(lambda: self.reset_prompt("chunk"))
        chunk_layout.addWidget(chunk_reset_btn)
        
        chunk_group.setLayout(chunk_layout)
        layout.addWidget(chunk_group)
        
        # 提示词说明
        info_label = QLabel('提示：自定义提示词会影响AI检查的效果，请谨慎修改。修改后可点击"恢复默认"按钮还原。')
        info_label.setStyleSheet("color: #666; font-style: italic;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        self.tab_widget.addTab(tab, "提示词")
        
        # 默认提示词缓存
        self._default_prompts = {}
        self._load_default_prompts()
        
    def _load_default_prompts(self):
        """加载默认提示词用于显示"""
        try:
            from peckproof.core.ai_checker import AIChecker
            self._default_prompts = {
                "system": AIChecker.DEFAULT_SYSTEM_PROMPT,
                "user": AIChecker.DEFAULT_USER_PROMPT,
                "chunk": AIChecker.DEFAULT_CHUNK_USER_PROMPT,
            }
        except Exception:
            self._default_prompts = {
                "system": "(无法加载默认系统提示词)",
                "user": "(无法加载默认用户提示词)",
                "chunk": "(无法加载默认分块提示词)",
            }
        
    def reset_prompt(self, prompt_type):
        """恢复指定提示词为默认值"""
        default_text = self._default_prompts.get(prompt_type, "")
        if prompt_type == "system":
            self.system_prompt_edit.setPlainText(default_text)
        elif prompt_type == "user":
            self.user_prompt_edit.setPlainText(default_text)
        elif prompt_type == "chunk":
            self.chunk_prompt_edit.setPlainText(default_text)
        
    def load_settings(self):
        """加载设置"""
        # 加载预设列表
        self.load_presets()
        
        # 加载检查类型
        check_types = self.config_manager.get_check_types()
        self.wrong_char_checkbox.setChecked(check_types.get("wrong_char", True))
        self.typo_checkbox.setChecked(check_types.get("typo", True))
        self.grammar_checkbox.setChecked(check_types.get("grammar", True))
        
        # 加载UI设置
        ui_config = self.config_manager.get_ui_config()
        self.font_size_spin.setValue(ui_config.get("font_size", 12))
        theme = ui_config.get("theme", "light")
        self.theme_combo.setCurrentText("浅色" if theme == "light" else "深色")
        
        # 加载API配置（从当前激活预设）
        self.load_preset_config_to_ui()
        
        # 加载忽略词
        ignore_words = self.config_manager.get_ignore_words()
        self.ignore_list.clear()
        for word in ignore_words:
            self.ignore_list.addItem(word)
            
        # 加载错误映射
        error_mapping = self.config_manager.get_error_mapping()
        self.mapping_list.clear()
        for mapping in error_mapping:
            error = mapping.get("error", "")
            correct = mapping.get("correct", "")
            self.mapping_list.addItem(f"{error} → {correct}")
            
        # 加载自定义提示词（如果为空则显示默认提示词，方便用户微调）
        custom_prompts = self.config_manager.get_custom_prompts()
        sys_prompt = custom_prompts.get("system_prompt", "")
        self.system_prompt_edit.setPlainText(sys_prompt if sys_prompt else self._default_prompts.get("system", ""))
        user_prompt = custom_prompts.get("user_prompt", "")
        self.user_prompt_edit.setPlainText(user_prompt if user_prompt else self._default_prompts.get("user", ""))
        chunk_prompt = custom_prompts.get("chunk_user_prompt", "")
        self.chunk_prompt_edit.setPlainText(chunk_prompt if chunk_prompt else self._default_prompts.get("chunk", ""))
        
    def save_settings(self):
        """保存设置"""
        try:
            # 保存检查类型
            check_types = {
                "wrong_char": self.wrong_char_checkbox.isChecked(),
                "typo": self.typo_checkbox.isChecked(),
                "grammar": self.grammar_checkbox.isChecked()
            }
            self.config_manager.set_check_types(check_types)
            
            # 保存UI设置
            ui_config = {
                "font_size": self.font_size_spin.value(),
                "theme": "light" if self.theme_combo.currentText() == "浅色" else "dark"
            }
            self.config_manager.set_ui_config(ui_config)
            
            # 保存当前预设的API配置
            self.save_current_preset_config()
            
            # 保存自定义提示词（如果与默认相同则保存空字符串，让AIChecker使用默认值）
            sys_text = self.system_prompt_edit.toPlainText().strip()
            user_text = self.user_prompt_edit.toPlainText().strip()
            chunk_text = self.chunk_prompt_edit.toPlainText().strip()
            custom_prompts = {
                "system_prompt": "" if sys_text == self._default_prompts.get("system", "").strip() else sys_text,
                "user_prompt": "" if user_text == self._default_prompts.get("user", "").strip() else user_text,
                "chunk_user_prompt": "" if chunk_text == self._default_prompts.get("chunk", "").strip() else chunk_text
            }
            self.config_manager.set_custom_prompts(custom_prompts)
            
            QMessageBox.information(self, "保存成功", "设置已保存。")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "保存失败", f"保存设置失败: {e}")
            
    def reset_settings(self):
        """重置设置"""
        reply = QMessageBox.question(
            self, "确认重置",
            "确定要重置所有设置为默认值吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 重置为默认值
            self.wrong_char_checkbox.setChecked(True)
            self.typo_checkbox.setChecked(True)
            self.grammar_checkbox.setChecked(True)
            self.font_size_spin.setValue(12)
            self.theme_combo.setCurrentText("浅色")
            self.base_url_edit.setText("https://api.deepseek.com")
            self.api_key_edit.setText("")
            self.model_combo.setCurrentText("deepseek-chat")
            self.timeout_spin.setValue(30)
            self.temp_spin.setValue(0.1)
            self.max_tokens_spin.setValue(16384)
            self.ignore_list.clear()
            self.mapping_list.clear()
            self.system_prompt_edit.setText("")
            self.user_prompt_edit.setText("")
            self.chunk_prompt_edit.setText("")
            
    def test_api_connection(self):
        """测试API连接"""
        # 获取当前填写的API配置
        base_url = self.base_url_edit.text().strip()
        api_key = self.api_key_edit.text().strip()
        model = self.model_combo.currentText().strip()
        
        # 验证必填字段
        if not base_url:
            QMessageBox.warning(self, "测试失败", "请先填写Base URL。")
            return
        if not api_key:
            QMessageBox.warning(self, "测试失败", "请先填写API Key。")
            return
        if not model:
            QMessageBox.warning(self, "测试失败", "请先选择或输入模型名称。")
            return
        
        # 禁用测试按钮，显示测试中状态
        self.test_button.setEnabled(False)
        self.test_button.setText("测试中...")
        
        try:
            # 导入httpx进行连接测试
            import httpx
            
            # 构建测试请求 - 使用轻量级的模型列表请求
            url = f"{base_url.rstrip('/')}/models"
            headers = {
                "Authorization": f"Bearer {api_key}"
            }
            
            # 发送请求测试连接
            timeout = self.timeout_spin.value()
            with httpx.Client(timeout=timeout) as client:
                response = client.get(url, headers=headers)
                
                if response.status_code == 200:
                    QMessageBox.information(self, "测试成功", 
                        f"API连接测试成功！\n\n"
                        f"Base URL: {base_url}\n"
                        f"模型: {model}\n"
                        f"状态码: {response.status_code}")
                elif response.status_code == 401:
                    QMessageBox.warning(self, "测试失败", 
                        "API Key无效，请检查配置。")
                elif response.status_code == 403:
                    QMessageBox.warning(self, "测试失败", 
                        "API Key权限不足，请检查配置。")
                else:
                    QMessageBox.warning(self, "测试失败", 
                        f"API返回异常状态码: {response.status_code}\n"
                        f"响应内容: {response.text[:200]}")
                    
        except httpx.TimeoutException:
            QMessageBox.warning(self, "测试失败", 
                f"连接超时（{timeout}秒），请检查网络连接或增加超时时间。")
        except httpx.ConnectError:
            QMessageBox.warning(self, "测试失败", 
                f"无法连接到服务器: {base_url}\n请检查Base URL是否正确。")
        except Exception as e:
            QMessageBox.critical(self, "测试失败", 
                f"API连接测试失败:\n{str(e)}")
        finally:
            # 恢复测试按钮
            self.test_button.setEnabled(True)
            self.test_button.setText("测试连接")
    
    # ==================== 预设管理方法 ====================
    
    def load_presets(self):
        """加载预设列表到下拉框"""
        self.preset_combo.blockSignals(True)
        self.preset_combo.clear()
        
        preset_names = self.config_manager.get_preset_list()
        self.preset_combo.addItems(preset_names)
        
        # 设置当前激活的预设
        active_idx = self.config_manager.get_active_preset_index()
        if 0 <= active_idx < self.preset_combo.count():
            self.preset_combo.setCurrentIndex(active_idx)
        
        self.preset_combo.blockSignals(False)
        
        # 更新删除按钮状态
        self.update_preset_buttons()
    
    def update_preset_buttons(self):
        """更新预设按钮状态"""
        count = self.preset_combo.count()
        # 至少保留一个预设
        self.delete_preset_btn.setEnabled(count > 1)
    
    def on_preset_changed(self, index: int):
        """预设选择改变时触发"""
        if index < 0:
            return
        
        # 先切换预设（set_active_preset_index不涉及数据同步）
        self.config_manager.set_active_preset_index(index)
        
        # 加载新预设的配置到UI
        self.load_preset_config_to_ui()
    
    def load_preset_config_to_ui(self):
        """将当前激活预设的配置加载到UI"""
        api = self.config_manager.get_api_config()
        
        self.base_url_edit.setText(api.get("base_url", ""))
        self.model_combo.setCurrentText(api.get("model", ""))
        self.timeout_spin.setValue(api.get("timeout", 30))
        self.temp_spin.setValue(api.get("temperature", 0.1))
        self.max_tokens_spin.setValue(api.get("max_tokens", 16384))
        
        # 解密API Key
        api_key_encrypted = api.get("api_key_encrypted", "")
        if api_key_encrypted:
            try:
                api_key = self.config_manager.decrypt_api_key(api_key_encrypted)
                self.api_key_edit.setText(api_key)
            except Exception as e:
                logger.error(f"解密API Key失败: {e}")
                self.api_key_edit.setText("")
        else:
            self.api_key_edit.setText("")
    
    def save_current_preset_config(self):
        """将UI中的配置保存到当前预设"""
        index = self.preset_combo.currentIndex()
        if index < 0:
            return
        
        api_key = self.api_key_edit.text().strip()
        if api_key:
            api_key_encrypted = self.config_manager.encrypt_api_key(api_key)
        else:
            api_key_encrypted = ""
        
        preset = {
            "name": self.preset_combo.currentText(),
            "base_url": self.base_url_edit.text().strip(),
            "api_key_encrypted": api_key_encrypted,
            "model": self.model_combo.currentText().strip(),
            "timeout": self.timeout_spin.value(),
            "temperature": self.temp_spin.value(),
            "max_tokens": self.max_tokens_spin.value()
        }
        self.config_manager.update_preset(index, preset)
    
    def add_preset(self):
        """新建预设"""
        from PySide6.QtWidgets import QInputDialog
        
        name, ok = QInputDialog.getText(self, "新建预设", "请输入预设名称:")
        if not ok or not name.strip():
            return
        
        name = name.strip()
        
        # 检查是否重名
        existing_names = self.config_manager.get_preset_list()
        if name in existing_names:
            QMessageBox.warning(self, "提示", "预设名称已存在，请使用其他名称。")
            return
        
        # 保存当前配置为新预设
        api_key = self.api_key_edit.text().strip()
        if api_key:
            api_key_encrypted = self.config_manager.encrypt_api_key(api_key)
        else:
            api_key_encrypted = ""
        
        preset = {
            "name": name,
            "base_url": self.base_url_edit.text().strip(),
            "api_key_encrypted": api_key_encrypted,
            "model": self.model_combo.currentText().strip(),
            "timeout": self.timeout_spin.value(),
            "temperature": self.temp_spin.value(),
            "max_tokens": self.max_tokens_spin.value()
        }
        
        new_idx = self.config_manager.add_preset(preset)
        self.load_presets()
        self.preset_combo.setCurrentIndex(new_idx)
        QMessageBox.information(self, "成功", f"预设 \"{name}\" 已创建！")
    
    def rename_preset(self):
        """重命名当前预设"""
        index = self.preset_combo.currentIndex()
        if index < 0:
            return
        
        current_name = self.preset_combo.currentText()
        new_name, ok = QInputDialog.getText(self, "重命名预设", "新名称:", text=current_name)
        if not ok or not new_name.strip():
            return
        
        new_name = new_name.strip()
        
        # 检查是否重名（排除自身）
        existing_names = self.config_manager.get_preset_list()
        if new_name in existing_names and new_name != current_name:
            QMessageBox.warning(self, "提示", "预设名称已存在，请使用其他名称。")
            return
        
        self.config_manager.rename_preset(index, new_name)
        self.load_presets()
    
    def delete_preset(self):
        """删除当前预设"""
        index = self.preset_combo.currentIndex()
        if index < 0:
            return
        
        count = self.preset_combo.count()
        if count <= 1:
            QMessageBox.warning(self, "提示", "至少需要保留一个预设。")
            return
        
        name = self.preset_combo.currentText()
        reply = QMessageBox.question(self, "确认删除", 
            f"确定要删除预设 \"{name}\" 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.config_manager.delete_preset(index)
            self.load_presets()
            QMessageBox.information(self, "成功", f"预设 \"{name}\" 已删除。")
    
    def add_ignore_word(self):
        """添加忽略词"""
        from PySide6.QtWidgets import QInputDialog
        
        word, ok = QInputDialog.getText(self, "添加忽略词", "请输入要忽略的词:")
        if ok and word:
            self.ignore_list.addItem(word)
            self.config_manager.add_ignore_word(word)
            
    def remove_ignore_word(self):
        """移除忽略词"""
        current_item = self.ignore_list.currentItem()
        if current_item:
            word = current_item.text()
            self.ignore_list.takeItem(self.ignore_list.row(current_item))
            self.config_manager.remove_ignore_word(word)
            
    def import_ignore_words(self):
        """导入忽略词"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入忽略词", "", "文本文件 (*.txt);;所有文件 (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    words = f.read().splitlines()
                    
                for word in words:
                    word = word.strip()
                    if word:
                        self.ignore_list.addItem(word)
                        self.config_manager.add_ignore_word(word)
                        
                QMessageBox.information(self, "导入成功", f"已导入 {len(words)} 个忽略词。")
                
            except Exception as e:
                QMessageBox.critical(self, "导入失败", f"导入忽略词失败: {e}")
                
    def add_error_mapping(self):
        """添加错误映射"""
        from PySide6.QtWidgets import QInputDialog
        
        error, ok = QInputDialog.getText(self, "添加错误映射", "请输入错误词:")
        if ok and error:
            correct, ok = QInputDialog.getText(self, "添加错误映射", "请输入正确词:")
            if ok and correct:
                self.mapping_list.addItem(f"{error} → {correct}")
                self.config_manager.add_error_mapping(error, correct)
                
    def remove_error_mapping(self):
        """移除错误映射"""
        current_item = self.mapping_list.currentItem()
        if current_item:
            text = current_item.text()
            error = text.split(" → ")[0] if " → " in text else text
            self.mapping_list.takeItem(self.mapping_list.row(current_item))
            self.config_manager.remove_error_mapping(error)
            
    def import_error_mappings(self):
        """导入错误映射"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入错误映射", "", "文本文件 (*.txt);;所有文件 (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.read().splitlines()
                    
                count = 0
                for line in lines:
                    if "→" in line:
                        parts = line.split("→")
                        if len(parts) == 2:
                            error = parts[0].strip()
                            correct = parts[1].strip()
                            if error and correct:
                                self.mapping_list.addItem(f"{error} → {correct}")
                                self.config_manager.add_error_mapping(error, correct)
                                count += 1
                                
                QMessageBox.information(self, "导入成功", f"已导入 {count} 个错误映射。")
                
            except Exception as e:
                QMessageBox.critical(self, "导入失败", f"导入错误映射失败: {e}")