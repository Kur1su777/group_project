#设置对话框的,配置应用程序设置

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QComboBox, QFileDialog,
    QGroupBox, QFormLayout, QMessageBox, QWidget
)
from PySide6.QtCore import Qt, Signal
from core.config_manager import ConfigManager


class SettingsDialog(QDialog):
    #设置对话框
    # 信号
    settings_saved = Signal(dict)  # 设置保存信号
    
    def __init__(self, config_manager: ConfigManager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        """设置UI布局"""
        self.setWindowTitle("设置")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # API 配置分组
        api_group = QGroupBox("API 配置")
        api_layout = QFormLayout()
        api_layout.setSpacing(12)
        
        # API 密钥输入区域
        api_key_layout = QHBoxLayout()
        api_key_layout.setSpacing(8)  # 设置控件间距
        api_key_layout.setContentsMargins(0, 0, 0, 0)  # 移除边距
        
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setPlaceholderText("请输入阿里云百炼 API Key")
        self.api_key_input.setToolTip("从阿里云百炼平台获取的 API 密钥")
        self.api_key_input.setFixedHeight(32)  # 设置统一高度
        api_key_layout.addWidget(self.api_key_input)
        
        # 显示/隐藏密钥按钮
        self.show_key_button = QPushButton("显示密钥")
        self.show_key_button.setCheckable(True)
        self.show_key_button.setFixedSize(70, 32)  # 设置固定尺寸
        # 设置自定义样式确保与输入框高度完全一致
        self.show_key_button.setStyleSheet("""
            QPushButton {
                height: 32px;
                min-height: 32px;
                max-height: 32px;
                padding: 0px 8px;
                border: 1px solid #555;
                border-radius: 4px;
                background-color: #3a3a3a;
                color: white;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
                border-color: #666;
            }
            QPushButton:pressed {
                background-color: #2a2a2a;
            }
            QPushButton:checked {
                background-color: #0078d4;
                border-color: #0078d4;
            }
        """)
        self.show_key_button.clicked.connect(self.toggle_api_key_visibility)
        api_key_layout.addWidget(self.show_key_button)
        
        # 创建一个容器widget来确保对齐
        api_key_widget = QWidget()
        api_key_widget.setLayout(api_key_layout)
        api_layout.addRow("API 密钥:", api_key_widget)
        
        api_group.setLayout(api_layout)
        layout.addWidget(api_group)
        
        # 保存设置分组
        save_group = QGroupBox("保存设置")
        save_layout = QFormLayout()
        save_layout.setSpacing(12)
        
        # 保存目录选择
        save_dir_layout = QHBoxLayout()
        save_dir_layout.setSpacing(8)  # 设置控件间距
        save_dir_layout.setContentsMargins(0, 0, 0, 0)  # 移除边距
        
        self.save_dir_input = QLineEdit()
        self.save_dir_input.setPlaceholderText("选择图片保存目录")
        self.save_dir_input.setToolTip("生成的图片将保存到此目录")
        self.save_dir_input.setFixedHeight(32)  # 设置统一高度
        save_dir_layout.addWidget(self.save_dir_input)
        
        self.browse_button = QPushButton("浏览...")
        self.browse_button.setFixedSize(80, 32)  # 设置固定尺寸
        # 设置自定义样式确保与输入框高度完全一致
        self.browse_button.setStyleSheet("""
            QPushButton {
                height: 32px;
                min-height: 32px;
                max-height: 32px;
                padding: 0px 8px;
                border: 1px solid #555;
                border-radius: 4px;
                background-color: #3a3a3a;
                color: white;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
                border-color: #666;
            }
            QPushButton:pressed {
                background-color: #2a2a2a;
            }
        """)
        self.browse_button.clicked.connect(self.browse_save_directory)
        save_dir_layout.addWidget(self.browse_button)
        
        # 创建一个容器widget来确保对齐
        save_dir_widget = QWidget()
        save_dir_widget.setLayout(save_dir_layout)
        save_layout.addRow("保存目录:", save_dir_widget)
        
        save_group.setLayout(save_layout)
        layout.addWidget(save_group)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 5)  # 设置距离底部边框5像素
        
        # 统一按钮样式：一致的背景色和加粗文字
        button_style = """
            QPushButton {
                background-color: #2a2a3e;
                color: #ffffff;
                border: 1px solid #3a3a4e;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-height: 32px;
            }
            QPushButton:hover {
                background-color: #2f2f45;
                border-color: #5865f2;
            }
            QPushButton:pressed {
                background-color: #252535;
            }
        """
        
        self.reset_button = QPushButton("恢复默认")
        self.reset_button.setFixedHeight(32)  # 设置统一高度
        self.reset_button.setStyleSheet(button_style)
        self.reset_button.clicked.connect(self.reset_to_default)
        button_layout.addWidget(self.reset_button)
        
        button_layout.addStretch()
        
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFixedHeight(32)  # 设置统一高度
        self.cancel_button.setStyleSheet(button_style)
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)
        
        self.save_button = QPushButton("保存")
        self.save_button.setFixedHeight(32)  # 设置统一高度
        self.save_button.setStyleSheet(button_style)
        self.save_button.clicked.connect(self.save_settings)
        button_layout.addWidget(self.save_button)
        
        layout.addLayout(button_layout)
    
    def load_settings(self):
        """从配置管理器加载设置"""
        # 加载 API 密钥
        api_key = self.config_manager.get_api_key()
        self.api_key_input.setText(api_key)
        
        # 加载保存目录
        save_dir = self.config_manager.get("save_dir", "./outputs")
        self.save_dir_input.setText(save_dir)

    
    def save_settings(self):
        """保存设置"""
        # 验证输入
        api_key = self.api_key_input.text().strip()
        save_dir = self.save_dir_input.text().strip()
        
        if not api_key:
            QMessageBox.warning(
                self,
                "输入错误",
                "请输入 API 密钥！"
            )
            return
        
        if not save_dir:
            QMessageBox.warning(
                self,
                "输入错误",
                "请选择保存目录！"
            )
            return
        
        # 保存到配置管理器
        self.config_manager.set_api_key(api_key)
        self.config_manager.set("save_dir", save_dir)
        # 默认尺寸保留在配置中，程序会自动记录上次选择的分辨率
        
        # 保存到文件
        if self.config_manager.save_config():
            # 发送信号
            settings = {
                'api_key': api_key,
                'save_dir': save_dir,
                'default_size': self.config_manager.get("default_size", "1328*1328")
            }
            self.settings_saved.emit(settings)
            
            QMessageBox.information(
                self,
                "保存成功",
                "设置已保存！"
            )
            self.accept()
        else:
            QMessageBox.critical(
                self,
                "保存失败",
                "保存设置失败，请检查文件权限！"
            )
    
    def reset_to_default(self):
        """恢复默认设置"""
        reply = QMessageBox.question(
            self,
            "确认重置",
            "确定要恢复默认设置吗？\n这将清除所有自定义配置。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 重置配置管理器
            self.config_manager.reset_to_default()
            self.config_manager.save_config()
            
            # 重新加载设置
            self.load_settings()
            
            QMessageBox.information(
                self,
                "重置成功",
                "已恢复默认设置！"
            )
    
    def browse_save_directory(self):
        """浏览选择保存目录"""
        current_dir = self.save_dir_input.text() or "./outputs"
        
        directory = QFileDialog.getExistingDirectory(
            self,
            "选择保存目录",
            current_dir,
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )
        
        if directory:
            self.save_dir_input.setText(directory)
    
    def toggle_api_key_visibility(self, checked: bool):
        """切换 API 密钥显示/隐藏"""
        if checked:
            self.api_key_input.setEchoMode(QLineEdit.Normal)
            self.show_key_button.setText("隐藏密钥")
        else:
            self.api_key_input.setEchoMode(QLineEdit.Password)
            self.show_key_button.setText("显示密钥")
    
    def get_settings(self) -> dict:
        #获取当前设置
        return {
            'api_key': self.api_key_input.text().strip(),
            'save_dir': self.save_dir_input.text().strip(),
            'default_size': self.config_manager.get("default_size", "1328*1328")
        }
