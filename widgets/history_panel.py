#历史记录面板组件 - 以缩略图网格形式展示历史记录
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QGridLayout, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QImage
from PIL import Image
import os
from core.thumbnail_cache import ThumbnailCache


class HistoryItemWidget(QWidget):
    """历史记录项组件"""
    # 信号
    clicked = Signal(dict)  # 点击信号，传递记录数据
    
    def __init__(self, record: dict, thumbnail_cache: ThumbnailCache = None, parent=None):
        super().__init__(parent)
        self.record = record
        self.thumbnail_cache = thumbnail_cache
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI布局"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)  # 统一5像素边距，确保一致性
        layout.setSpacing(0)
        
        # 设置整体样式 - 适合单列垂直排列，移除边框
        self.setStyleSheet("""
            HistoryItemWidget {
                background-color: #252535;
                border: none;
                border-radius: 8px;
            }
            HistoryItemWidget:hover {
                background-color: #2a2a3e;
            }
        """)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(190, 120)
        
        # 缩略图 - 调整为横向布局
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setAlignment(Qt.AlignCenter)
        self.thumbnail_label.setFixedSize(174, 108)  # 减小尺寸，确保左右间距一致
        self.thumbnail_label.setStyleSheet("""
            QLabel {
                background-color: #1e1e2e;
                border: none;
                border-radius: 6px;
                margin: 0px;
                padding: 2px;
            }
        """)
        
        # 加载缩略图
        self.load_thumbnail()
        
        layout.addWidget(self.thumbnail_label)
    
    def load_thumbnail(self):
        """加载缩略图（使用缓存）"""
        local_path = self.record.get('local_path', '')
        
        if local_path and os.path.exists(local_path):
            try:
                # 使用缓存管理器获取缩略图
                if self.thumbnail_cache:
                    pixmap = self.thumbnail_cache.get_thumbnail(local_path)
                else:
                    # 回退到直接创建
                    pixmap = self.create_thumbnail(local_path, 164, 164)
                
                if pixmap and not pixmap.isNull():
                    # 缩放到固定尺寸 - 适应新的横向布局
                    scaled_pixmap = pixmap.scaled(
                        174, 108,
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                    self.thumbnail_label.setPixmap(scaled_pixmap)
                else:
                    self.thumbnail_label.setText("加载失败")
            except Exception as e:
                print(f"加载缩略图失败: {e}")
                self.thumbnail_label.setText("加载失败")
        else:
            self.thumbnail_label.setText("图片不存在")
    
    def create_thumbnail(self, image_path: str, width: int, height: int) -> QPixmap:
        #创建缩略图
        try:
            # 使用 PIL 加载图片
            pil_image = Image.open(image_path)
            
            # 转换为 RGB 模式
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # 创建缩略图（保持宽高比）
            pil_image.thumbnail((width, height), Image.Resampling.LANCZOS)
            
            # 转换为 QImage
            image_data = pil_image.tobytes("raw", "RGB")
            qimage = QImage(
                image_data,
                pil_image.width,
                pil_image.height,
                pil_image.width * 3,
                QImage.Format_RGB888
            )
            
            return QPixmap.fromImage(qimage)
            
        except Exception as e:
            print(f"创建缩略图失败: {e}")
            return None
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.record)
        super().mousePressEvent(event)


class HistoryPanelWidget(QWidget):
    """历史记录面板组件"""
    
    # 信号
    item_clicked = Signal(dict)  # 历史项点击信号
    
    def __init__(self, parent=None):
        """初始化历史记录面板"""
        super().__init__(parent)
        self.history_items = []
        self.thumbnail_cache = ThumbnailCache()  # 初始化缩略图缓存
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI布局"""
        # 为整个面板添加统一边框
        self.setStyleSheet("""
            HistoryPanelWidget {
                background-color: #1e1e2e;
                border: 2px solid #3a3a4e;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)  # 统一5像素边距
        layout.setSpacing(5)
        
        # 滚动区域
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)  # 隐藏垂直滚动条
        # 移除滚动区域的边框和背景
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)
        
        # 垂直布局容器（单列）
        self.list_widget = QWidget()
        # 为列表容器设置无边框透明样式
        self.list_widget.setStyleSheet("""
            QWidget {
                border: none;
                background: transparent;
                margin: 0px;
                padding: 0px;
            }
        """)
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setSpacing(8)
        self.list_layout.setAlignment(Qt.AlignTop)
        self.list_layout.setContentsMargins(0, 0, 0, 0) 
        
        self.scroll_area.setWidget(self.list_widget)
        layout.addWidget(self.scroll_area)
        
        # 空状态提示
        self.empty_label = QLabel("暂无历史记录")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("""
            QLabel {
                color: #72767d;
                font-size: 14px;
                padding: 40px;
            }
        """)
        self.empty_label.hide()
        layout.addWidget(self.empty_label)
        
        # 清空按钮 - 移到底部
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 5, 0, 5)  # 上下边距各5像素
        button_layout.addStretch()
        
        self.clear_button = QPushButton("清空历史")
        self.clear_button.setObjectName("dangerButton")
        self.clear_button.setFixedHeight(16)  
        self.clear_button.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                border: 1px solid #dc3545;
                border-radius: 4px;
                color: #ffffff;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 8px;
            }
            QPushButton:hover {
                background-color: #c82333;
                border-color: #bd2130;
            }
            QPushButton:pressed {
                background-color: #bd2130;
            }
        """)
        button_layout.addWidget(self.clear_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
    
    def load_history(self, records: list):
        # 清空现有项
        self.clear_items()
        
        if not records:
            self.show_empty_state()
            return
        
        self.hide_empty_state()
        
        # 添加历史项（单列垂直排列，最新的在上方）
        for record in reversed(records):  # 反转列表，最新的在上方
            item = HistoryItemWidget(record, self.thumbnail_cache)
            item.clicked.connect(self.on_item_clicked)
            
            self.list_layout.addWidget(item)
            self.history_items.append(item)
    
    def add_item(self, record: dict):#添加单个历史项
        self.hide_empty_state()
        
        # 创建新项
        item = HistoryItemWidget(record, self.thumbnail_cache)
        item.clicked.connect(self.on_item_clicked)
        
        # 插入到开头（最新的在上方）
        self.list_layout.insertWidget(0, item)
        self.history_items.insert(0, item)
    

    
    def clear_items(self):
        """清空所有历史项"""
        for item in self.history_items:
            item.deleteLater()
        self.history_items.clear()
    
    def clear_all(self):
        """清空所有历史记录"""
        self.clear_items()
        # 清空缩略图缓存
        self.thumbnail_cache.clear_all_cache()
        self.show_empty_state()
    
    def show_empty_state(self):
        """显示空状态"""
        self.scroll_area.hide()
        self.empty_label.show()
    
    def hide_empty_state(self):
        """隐藏空状态"""
        self.empty_label.hide()
        self.scroll_area.show()
    
    def on_item_clicked(self, record: dict):

        self.item_clicked.emit(record)
    
    def get_clear_button(self) -> QPushButton:
        return self.clear_button
