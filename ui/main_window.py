#主窗口，最开始的应用程序主界面

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTextEdit, QComboBox,
    QCheckBox, QStatusBar, QMessageBox, QFileDialog, QProgressBar
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
import os
import sys

from ui.styles import get_dark_theme_stylesheet
from ui.settings_dialog import SettingsDialog
from core.config_manager import ConfigManager
from core.history_manager import HistoryManager
from widgets.image_preview import ImagePreviewWidget
from widgets.history_panel import HistoryPanelWidget
from workers.generation_worker import ImageGeneratorWorker, BatchImageGeneratorWorker, PromptOptimizerWorker
from qwen_image_service import QwenImageService


class MainWindow(QMainWindow):
    def __init__(self, config_manager: ConfigManager, history_manager: HistoryManager):

        super().__init__()
        self.config_manager = config_manager
        self.history_manager = history_manager
        self.qwen_service = None
        self.current_worker = None
        
        self.setup_ui()
        self.apply_dark_theme()
        self.load_initial_data()
    
    def setup_ui(self):
        self.setWindowTitle("AI图像生成器")
        self.setMinimumSize(1200, 800)

        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # 主内容区域（中间内容+右侧历史）
        content_layout = QHBoxLayout()
        content_layout.setSpacing(0)   

        # 中间区域
        middle_widget = QWidget()
        middle_layout = QVBoxLayout(middle_widget)
        middle_layout.setContentsMargins(0, 0, 16, 0)   
        middle_layout.setSpacing(10)
        
        self.setup_preview_area(middle_layout)
        self.setup_input_area(middle_layout)
        
        content_layout.addWidget(middle_widget, 1)   
        
        # 右侧历史记录面板
        self.setup_history_panel(content_layout)
        
        main_layout.addLayout(content_layout)

        self.setup_status_bar()
    
    def setup_api_config_area(self, parent_layout):
        config_widget = QWidget()
        config_widget.setStyleSheet("""
            QWidget {
                background-color: #252535;
                border: 1px solid #3a3a4e;
                border-radius: 8px;
                padding: 8px 12px;
            }
        """)
        
        config_layout = QHBoxLayout(config_widget)
        config_layout.setSpacing(12)

        api_label = QLabel("API 密钥:")
        api_label.setStyleSheet("color: #ffffff; font-weight: 500;")
        config_layout.addWidget(api_label)
        
        # API 状态显示
        self.api_status_label = QLabel("未配置")
        self.api_status_label.setStyleSheet("color: #ff6b6b; font-weight: 500;")
        config_layout.addWidget(self.api_status_label)

        config_layout.addStretch()
        
        parent_layout.addWidget(config_widget)
    

    
    def setup_input_area(self, parent_layout):
        #设置输入区域
        input_widget = QWidget()
        input_widget.setStyleSheet("""
            QWidget {
                background-color: #252535;
                border: 1px solid #3a3a4e;
                border-radius: 8px;
                padding: 4px;
            }
        """)
        
        input_layout = QVBoxLayout(input_widget)
        input_layout.setSpacing(1)
        input_layout.setContentsMargins(4, 3, 4, 3)
        
        # Prompt 输入框 
        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText("请输入图片描述，例如：一只戴着红围巾的猫在雪地上玩耍")
        self.prompt_input.setToolTip("输入详细的图片描述，AI 将根据描述生成图片")
        self.prompt_input.setMinimumHeight(50)
        self.prompt_input.setMaximumHeight(80)
        input_layout.addWidget(self.prompt_input)

        input_layout.addSpacing(1)

        bottom_controls_layout = QHBoxLayout()
        bottom_controls_layout.setSpacing(4)
        bottom_controls_layout.setAlignment(Qt.AlignVCenter)  # 设置垂直居中对齐

        #按钮样式
        button_style = """
            QPushButton {
                background-color: #4a4a5e;
                border: 1px solid #5a5a6e;
                border-radius: 6px;
                color: #ffffff;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a5a6e;
                border-color: #6a6a7e;
            }
            QPushButton:pressed {
                background-color: #3a3a4e;
            }
        """

        #优化描述按钮
        self.optimize_prompt_button = QPushButton("优化描述")
        self.optimize_prompt_button.setFixedHeight(32)
        self.optimize_prompt_button.setFixedWidth(80)
        self.optimize_prompt_button.setStyleSheet(button_style)
        self.optimize_prompt_button.setToolTip("点击优化当前描述，使其更加详细和准确")
        self.optimize_prompt_button.clicked.connect(self.on_optimize_prompt_clicked)
        bottom_controls_layout.addWidget(self.optimize_prompt_button, 0, Qt.AlignVCenter)
        
        #图片尺寸下拉框
        self.size_combo = QComboBox()
        self.size_combo.addItems([
            "1664*928",
            "1472*1140",
            "1328*1328",
            "1140*1472",
            "928*1664"
        ])
        self.size_combo.setCurrentText("1328*1328")
        self.size_combo.setToolTip("选择生成图片的尺寸")
        self.size_combo.setFixedWidth(120)
        self.size_combo.setFixedHeight(32)
        self.size_combo.currentTextChanged.connect(self.on_size_changed)
        self.size_combo.setStyleSheet("""
            QComboBox {
                background-color: #4a4a5e;
                border: 1px solid #5a5a6e;
                border-radius: 6px;
                color: #ffffff;
                font-size: 12px;
                font-weight: bold;
                text-align: center;
                height: 32px;
                min-height: 32px;
                max-height: 32px;
            }
            QComboBox:hover {
                background-color: #5a5a6e;
                border-color: #6a6a7e;
            }
            QComboBox:pressed {
                background-color: #3a3a4e;
            }
            QComboBox::drop-down {
                border: none;
                width: 0px;
            }
            QComboBox::down-arrow {
                image: none;
                border: none;
                width: 0px;
                height: 0px;
            }
            QComboBox QAbstractItemView {
                background-color: #4a4a5e;
                border: 1px solid #5a5a6e;
                color: #ffffff;
                font-weight: bold;
                selection-background-color: #28a745;
            }
        """)
        bottom_controls_layout.addWidget(self.size_combo, 0, Qt.AlignVCenter)
        
        # 生成图片按钮
        self.generate_button = QPushButton("生成图片")
        self.generate_button.setFixedHeight(32)
        self.generate_button.setFixedWidth(80)
        self.generate_button.setStyleSheet(button_style)
        self.generate_button.clicked.connect(self.on_generate_clicked)
        bottom_controls_layout.addWidget(self.generate_button, 0, Qt.AlignVCenter)
        
        #清空输入按钮
        self.clear_input_button = QPushButton("清空输入")
        self.clear_input_button.setFixedHeight(32)
        self.clear_input_button.setFixedWidth(80)
        self.clear_input_button.setStyleSheet(button_style)
        self.clear_input_button.clicked.connect(self.on_clear_input_clicked)
        bottom_controls_layout.addWidget(self.clear_input_button, 0, Qt.AlignVCenter)
        
        #批量生成模式切换按钮
        self.batch_mode_button = QPushButton("批量生成模式")
        self.batch_mode_button.setFixedHeight(32)
        self.batch_mode_button.setFixedWidth(120)
        self.batch_mode_button.setCheckable(True)   
        self.batch_mode_button.setToolTip("启用后可输入多行描述，每行生成一张图片")
        self.batch_mode_button.clicked.connect(self.on_batch_mode_changed)
        # 切换按钮样式
        self.batch_mode_button.setStyleSheet("""
            QPushButton {
                background-color: #4a4a5e;
                border: 1px solid #5a5a6e;
                border-radius: 6px;
                color: #ffffff;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a5a6e;
                border-color: #6a6a7e;
            }
            QPushButton:pressed {
                background-color: #3a3a4e;
            }
            QPushButton:checked {
                background-color: #28a745;
                border-color: #1e7e34;
                color: #ffffff;
            }
            QPushButton:checked:hover {
                background-color: #34ce57;
                border-color: #28a745;
            }
        """)
        bottom_controls_layout.addWidget(self.batch_mode_button, 0, Qt.AlignVCenter)
        
        # 另存为按钮
        self.save_as_button = QPushButton("另存为")
        self.save_as_button.setFixedHeight(32)
        self.save_as_button.setFixedWidth(80)
        self.save_as_button.setStyleSheet(button_style)
        self.save_as_button.clicked.connect(self.on_save_as_clicked)
        self.save_as_button.setEnabled(False)
        bottom_controls_layout.addWidget(self.save_as_button, 0, Qt.AlignVCenter)
        
        #在文件夹中打开按钮
        self.open_folder_button = QPushButton("在文件夹中打开")
        self.open_folder_button.setFixedHeight(32)
        self.open_folder_button.setFixedWidth(120)
        self.open_folder_button.setStyleSheet(button_style)
        self.open_folder_button.clicked.connect(self.on_open_folder_clicked)
        self.open_folder_button.setEnabled(False)
        bottom_controls_layout.addWidget(self.open_folder_button, 0, Qt.AlignVCenter)

        bottom_controls_layout.addStretch()
        
        #设置按钮
        self.settings_button = QPushButton("设置")
        self.settings_button.setFixedHeight(32)
        self.settings_button.setFixedWidth(60)
        self.settings_button.setStyleSheet(button_style)
        self.settings_button.clicked.connect(self.on_settings_clicked)
        bottom_controls_layout.addWidget(self.settings_button, 0, Qt.AlignVCenter)

        bottom_controls_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.addLayout(bottom_controls_layout)
        
        parent_layout.addWidget(input_widget)

    def setup_preview_area(self, parent_layout):

        preview_widget = QWidget()
        preview_widget.setStyleSheet("""
            QWidget {
                background-color: transparent;
                border: none;
                padding: 0px;
            }
        """)
        
        preview_layout = QVBoxLayout(preview_widget)
        preview_layout.setSpacing(0)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        
        # 图片预览组件
        self.image_preview = ImagePreviewWidget()
        preview_layout.addWidget(self.image_preview)
                
        parent_layout.addWidget(preview_widget)
    
    def setup_history_panel(self, parent_layout):
        # 创建历史记录容器，添加边框样式
        history_container = QWidget()
        history_container.setStyleSheet("""
            QWidget {
                background-color: #252535;
                border: 1px solid #3a3a4e;
                border-radius: 8px;
                padding: 16px;
            }
        """)
        
        container_layout = QVBoxLayout(history_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(12)
        
        # 创建历史面板组件
        self.history_panel = HistoryPanelWidget()
        self.history_panel.item_clicked.connect(self.on_history_item_clicked)
        self.history_panel.get_clear_button().clicked.connect(self.on_clear_history_clicked)
        
        container_layout.addWidget(self.history_panel)
        
        # 设置固定宽度，与图片缩略图宽度一致
        history_container.setFixedWidth(220)
        parent_layout.addWidget(history_container)
    
    def setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")
        
        # 创建进度条并添加到状态栏
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("正在生成... %p%")
        self.progress_bar.setFixedWidth(200)  # 设置固定宽度
        self.progress_bar.setFixedHeight(20)  # 设置固定高度
        self.progress_bar.hide()  # 初始隐藏
        self.status_bar.addPermanentWidget(self.progress_bar)  # 添加到状态栏右侧
    
    def show_generation_progress(self, mode: str, total: int = 0, current: int = 0, message: str = ""):

        if mode == "hide":
            # 隐藏进度条
            self.progress_bar.hide()
            return
            
        # 显示进度条
        self.progress_bar.show()
        
        if mode == "single":
            # 单张生成模式
            self.progress_bar.setRange(0, 0)
            self.progress_bar.setFormat("正在生成... %p%")
            if message:
                self.status_bar.showMessage(message)
            else:
                self.status_bar.showMessage("正在生成图片...")
                
        elif mode == "batch":
            # 批量生成模式：确定进度
            self.progress_bar.setRange(0, total)
            self.progress_bar.setValue(current)
            self.progress_bar.setFormat(f"批量生成 ({current}/{total}) %p%")
            if message:
                self.status_bar.showMessage(message)
            else:
                self.status_bar.showMessage(f"正在批量生成 {total} 张图片...")
    
    def update_generation_progress(self, current: int, total: int, message: str = ""):

        self.progress_bar.setValue(current)
        if message:
            self.status_bar.showMessage(message)
        

    
    def apply_dark_theme(self):
        #应用深色主题
        stylesheet = get_dark_theme_stylesheet()
        self.setStyleSheet(stylesheet)
    
    def load_initial_data(self):#加载初始数据
        # 加载 API 密钥
        api_key = self.config_manager.get_api_key()
        
        # 加载默认尺寸
        default_size = self.config_manager.get("default_size", "1328*1328")
        index = self.size_combo.findText(default_size)
        if index >= 0:
            self.size_combo.setCurrentIndex(index)
        
        # 初始化
        if api_key:
            save_dir = self.config_manager.get("save_dir", "./outputs")
            self.qwen_service = QwenImageService(api_key=api_key, save_dir=save_dir)
        
        # 加载历史记录
        records = self.history_manager.get_all_records()
        self.history_panel.load_history(records)
        
        # 检查 API 密钥
        if not api_key:
            self.generate_button.setEnabled(False)
            self.show_message("请先在设置中配置 API 密钥", "warning")
    

    
    def on_settings_clicked(self):
        dialog = SettingsDialog(self.config_manager, self)
        dialog.settings_saved.connect(self.on_settings_saved)
        dialog.exec()
    
    def on_optimize_prompt_clicked(self):
        """
        优化描述按钮的点击事件处理函数。
        使用AI优化当前输入的描述，使其更加详细和准确。
        """
        current_prompt = self.prompt_input.toPlainText().strip()
        
        if not current_prompt:
            self.update_status_only("请先输入描述内容", "warning")
            return
        
        # 检查API配置
        if not self.qwen_service:
            self.update_status_only("请先在设置中配置API密钥", "warning")
            return
        
        # 禁用按钮，显示加载状态和进度条
        self.optimize_prompt_button.setEnabled(False)
        self.optimize_prompt_button.setText("优化中...")
        
        # 显示进度条
        self.show_generation_progress("single", message="正在优化描述...")
        
        # 创建并启动优化工作线程
        self.optimizer_worker = PromptOptimizerWorker(self.qwen_service, current_prompt)
        self.optimizer_worker.optimization_completed.connect(self.on_optimization_completed)
        self.optimizer_worker.optimization_failed.connect(self.on_optimization_failed)
        self.optimizer_worker.finished.connect(self.on_optimization_finished)
        self.optimizer_worker.start()
    
    def on_optimization_completed(self, optimized_prompt: str):
        # 将优化后的描述设置到输入框
        self.prompt_input.setPlainText(optimized_prompt)
        self.update_status_only("描述已优化完成！", "success")
    
    def on_optimization_failed(self, error_message: str):
        """优化描述失败"""
        self.update_status_only(error_message, "error")
    
    def on_optimization_finished(self):
        """优化描述工作线程结束"""
        # 恢复按钮状态并隐藏进度条
        self.optimize_prompt_button.setEnabled(True)
        self.optimize_prompt_button.setText("优化描述")
        self.show_generation_progress("hide")
        
        # 清理工作线程
        if hasattr(self, 'optimizer_worker'):
            self.optimizer_worker.deleteLater()
            delattr(self, 'optimizer_worker')
    
    def on_settings_saved(self, settings: dict):
        """设置保存后的处理"""
        # 更新默认尺寸
        default_size = settings.get('default_size', '1328*1328')
        index = self.size_combo.findText(default_size)
        if index >= 0:
            self.size_combo.setCurrentIndex(index)
        
        # 重新初始化服务
        api_key = settings.get('api_key', '')
        save_dir = settings.get('save_dir', './outputs')
        if api_key:
            self.qwen_service = QwenImageService(api_key=api_key, save_dir=save_dir)
            self.generate_button.setEnabled(True)
    
    def on_size_changed(self, new_size: str):
        """
        处理尺寸变化事件，自动保存用户选择的分辨率
        
        Args:
            new_size: 新选择的尺寸
        """
        # 保存用户选择的分辨率到配置
        self.config_manager.set("default_size", new_size)
        self.config_manager.save_config()
    
    def on_batch_mode_changed(self):
        """批量生成模式切换"""
        # 获取当前按钮状态
        is_batch_mode = self.batch_mode_button.isChecked()
        
        if is_batch_mode:
            self.prompt_input.setPlaceholderText("请输入多行图片描述，每行一个描述")
            self.generate_button.setText("批量生成")
            self.update_status_only("已切换到批量生成模式", "success")
        else:
            self.prompt_input.setPlaceholderText("请输入图片描述，例如：一只戴着红围巾的猫在雪地上玩耍")
            self.generate_button.setText("生成图片")
            self.update_status_only("已切换到单张生成模式", "success")
    
    def on_generate_clicked(self):
        """生成图片按钮点击"""
        # 验证 API 密钥
        if not self.qwen_service:
            self.show_message("请先配置 API 密钥", "error")
            return
        
        # 获取输入
        prompt_text = self.prompt_input.toPlainText().strip()
        if not prompt_text:
            self.update_status_only("请输入图片描述", "warning")
            return
        
        # 获取尺寸
        size = self.size_combo.currentText()
        
        # 检查是否批量模式
        is_batch = self.batch_mode_button.isChecked()
        
        if is_batch:
            # 批量生成
            prompts = [p.strip() for p in prompt_text.split('\n') if p.strip()]
            if not prompts:
                self.show_message("请输入有效的图片描述", "warning")
                return
            
            self.start_batch_generation(prompts, size)
        else:
            # 单张生成
            self.start_single_generation(prompt_text, size)
    
    def start_single_generation(self, prompt: str, size: str):
        """开始单张图片生成"""
        # 禁用按钮
        self.generate_button.setEnabled(False)
        self.generate_button.setText("生成中...")
        
        # 使用统一的进度条显示方法
        self.show_generation_progress("single")
        
        # 创建工作线程
        self.current_worker = ImageGeneratorWorker(
            self.qwen_service,
            [prompt],
            size
        )
        
        # 连接信号
        self.current_worker.generation_completed.connect(self.on_generation_completed)
        self.current_worker.generation_failed.connect(self.on_generation_failed)
        self.current_worker.finished.connect(self.on_worker_finished)
        
        # 启动线程
        self.current_worker.start()
    
    def start_batch_generation(self, prompts: list, size: str):
        """开始批量图片生成"""
        # 禁用按钮
        self.generate_button.setEnabled(False)
        self.generate_button.setText(f"批量生成中 (0/{len(prompts)})")
        
        # 使用统一的进度条显示方法
        self.show_generation_progress("batch", total=len(prompts), current=0)
        
        # 创建批量工作线程
        self.current_worker = BatchImageGeneratorWorker(
            self.qwen_service,
            prompts,
            size
        )
        
        # 连接信号
        self.current_worker.progress_updated.connect(self.on_batch_progress_updated)
        self.current_worker.single_completed.connect(self.on_generation_completed)
        self.current_worker.single_failed.connect(self.on_batch_single_failed)
        self.current_worker.all_completed.connect(self.on_batch_all_completed)
        self.current_worker.finished.connect(self.on_worker_finished)
        
        # 启动线程
        self.current_worker.start()

    def on_generation_completed(self, result: dict):
        """图片生成完成"""
        # 添加到历史记录
        self.history_manager.add_record(result)
        
        # 更新预览
        self.update_preview(result)
        
        # 更新历史面板
        self.history_panel.add_item(result)
        
        # 启用操作按钮
        self.save_as_button.setEnabled(True)
        self.open_folder_button.setEnabled(True)
        
        self.update_status_only("图片生成成功", "success")
    
    def on_generation_failed(self, error_msg: str):
        """图片生成失败"""
        self.show_message(f"生成失败: {error_msg}", "error")
    
    def on_batch_progress_updated(self, current: int, total: int, prompt: str):
        #批量生成进度更新
        # 使用统一的进度更新方法
        self.update_generation_progress(current, total, f"正在生成: {prompt}")
        self.generate_button.setText(f"生成 ({current}/{total})")
    
    def on_batch_single_failed(self, prompt: str, error: str):
        """批量生成中单个失败"""
        print(f"生成失败 [{prompt}]: {error}")
    
    def on_batch_all_completed(self, results: list):
        """批量生成全部完成"""
        succeeded = sum(1 for r in results if r.get('status') == 'SUCCEEDED')
        failed = len(results) - succeeded
        
        self.show_message(
            f"批量生成完成！成功: {succeeded}, 失败: {failed}",
            "success" if failed == 0 else "warning"
        )
    
    def on_worker_finished(self):
        """工作线程完成"""
        # 恢复按钮
        self.generate_button.setEnabled(True)
        if self.batch_mode_button.isChecked():
            self.generate_button.setText("批量生成")
        else:
            self.generate_button.setText("生成图片")
        
        # 使用统一的进度条隐藏方法
        self.show_generation_progress("hide")
        
        self.status_bar.showMessage("就绪")
        
        # 清理工作线程
        if self.current_worker:
            self.current_worker.deleteLater()
            self.current_worker = None
    
    def on_clear_input_clicked(self):
        """清空输入按钮点击"""
        self.prompt_input.clear()
    
    def on_save_as_clicked(self):
        """另存为按钮点击"""
        current_path = self.image_preview.get_current_image_path()
        if not current_path or not os.path.exists(current_path):
            self.update_status_only("没有可保存的图片", "warning")
            return
        
        # 打开保存对话框
        file_name, _ = QFileDialog.getSaveFileName(
            self,
            "保存图片",
            "image.png",
            "PNG 图片 (*.png);;所有文件 (*.*)"
        )
        
        if file_name:
            try:
                import shutil
                
                # 检查目标目录是否存在
                target_dir = os.path.dirname(file_name)
                if not os.path.exists(target_dir):
                    os.makedirs(target_dir, exist_ok=True)
                
                # 检查目标目录写入权限
                if not os.access(target_dir, os.W_OK):
                    self.update_status_only("目标目录无写入权限", "error")
                    return
                
                # 检查磁盘空间
                file_size = os.path.getsize(current_path)
                stat = shutil.disk_usage(target_dir)
                if stat.free < file_size + 1024 * 1024:  # 文件大小 + 1MB 缓冲
                    self.update_status_only(f"磁盘空间不足：剩余 {stat.free / 1024 / 1024:.2f}MB", "error")
                    return
                
                # 复制文件
                shutil.copy2(current_path, file_name)
                self.update_status_only("图片保存成功", "success")
            except PermissionError:
                self.update_status_only("保存失败: 权限不足", "error")
            except OSError as e:
                self.update_status_only(f"保存失败: {str(e)}", "error")
            except Exception as e:
                self.update_status_only(f"保存失败: {str(e)}", "error")
    
    def on_open_folder_clicked(self):
        """在文件夹中打开按钮点击"""
        current_path = self.image_preview.get_current_image_path()
        if not current_path:
            self.update_status_only("当前没有选中的图片", "warning")
            return
        
        # 规范化路径，处理相对路径和路径分隔符
        normalized_path = os.path.normpath(os.path.abspath(current_path))
        
        if not os.path.exists(normalized_path):
            self.update_status_only(f"图片文件不存在: {normalized_path}", "warning")
            return
        
        # 获取文件所在文件夹
        folder_path = os.path.dirname(normalized_path)
        
        if not os.path.exists(folder_path):
            self.update_status_only(f"文件夹不存在: {folder_path}", "warning")
            return
        
        try:
            if sys.platform == 'win32':
                os.startfile(folder_path)
            elif sys.platform == 'darwin':
                os.system(f'open "{folder_path}"')
            else:
                os.system(f'xdg-open "{folder_path}"')
            self.update_status_only(f"已打开文件夹: {folder_path}", "success")
        except Exception as e:
            self.update_status_only(f"打开文件夹失败: {str(e)}", "error")
    
    def on_history_item_clicked(self, record: dict):
        """历史记录项点击"""
        self.update_preview(record)
        
        # 启用操作按钮
        self.save_as_button.setEnabled(True)
        self.open_folder_button.setEnabled(True)
    
    def on_clear_history_clicked(self):
        """清空历史按钮点击"""
        reply = QMessageBox.question(
            self,
            "确认清空",
            "确定要清空所有历史记录吗？\n此操作不可恢复。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.history_manager.clear_history()
            self.history_panel.clear_all()
            self.image_preview.clear()
            self.save_as_button.setEnabled(False)
            self.open_folder_button.setEnabled(False)
            self.update_status_only("历史记录已清空", "success")
    
    def update_preview(self, image_data: dict):
        """
        更新图片预览
        
        Args:
            image_data: 图片数据字典
        """
        local_path = image_data.get('local_path')
        if local_path and os.path.exists(local_path):
            self.image_preview.set_image(local_path)
            self.image_preview.set_info(image_data)
        else:
            self.show_message("图片文件不存在", "warning")
    
    def show_message(self, message: str, msg_type: str = "info"):
        """
        显示消息提示（仅在状态栏显示）
        
        Args:
            message: 消息内容
            msg_type: 消息类型 (success, warning, error, info)
        """
        # 在状态栏显示消息
        self.status_bar.showMessage(message)
        
        # 根据类型设置状态栏颜色
        if msg_type == "success":
            self.status_bar.setStyleSheet("QStatusBar { color: #43b581; }")
        elif msg_type == "warning":
            self.status_bar.setStyleSheet("QStatusBar { color: #faa61a; }")
        elif msg_type == "error":
            self.status_bar.setStyleSheet("QStatusBar { color: #f04747; }")
        else:
            self.status_bar.setStyleSheet("")
        
        # 3秒后恢复状态栏
        QTimer.singleShot(3000, lambda: self.status_bar.setStyleSheet(""))
        QTimer.singleShot(3000, lambda: self.status_bar.showMessage("就绪"))
    
    def update_status_only(self, message: str, msg_type: str = "info"):
        """
        只更新状态栏消息，不显示浮动弹出框
        
        Args:
            message: 消息内容
            msg_type: 消息类型 (success, warning, error, info)
        """
        # 在状态栏显示消息
        self.status_bar.showMessage(message)
        
        # 根据类型设置状态栏颜色
        if msg_type == "success":
            self.status_bar.setStyleSheet("QStatusBar { color: #43b581; }")
        elif msg_type == "warning":
            self.status_bar.setStyleSheet("QStatusBar { color: #faa61a; }")
        elif msg_type == "error":
            self.status_bar.setStyleSheet("QStatusBar { color: #f04747; }")
        else:
            self.status_bar.setStyleSheet("")
        
        # 3秒后恢复状态栏
        QTimer.singleShot(3000, lambda: self.status_bar.setStyleSheet(""))
        QTimer.singleShot(3000, lambda: self.status_bar.showMessage("就绪"))
    

    
    def closeEvent(self, event):
        """窗口关闭事件"""
        # 如果有正在运行的工作线程，先取消
        if self.current_worker and self.current_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "确认退出",
                "图片生成正在进行中，确定要退出吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.No:
                event.ignore()
                return
            
            # 取消工作线程
            if hasattr(self.current_worker, 'cancel'):
                self.current_worker.cancel()
            self.current_worker.wait()
        
        event.accept()
