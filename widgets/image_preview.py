#显示生成的图片及详细信息
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QScrollArea, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QImage
from PIL import Image
import os


class ImagePreviewWidget(QWidget):
    
    # 信号
    image_loaded = Signal(str)  # 图片加载完成信号
    
    def __init__(self, parent=None):
        """初始化图片预览组件"""
        super().__init__(parent)
        self.current_image_path = None
        self.current_pixmap = None
        self.original_pil_image = None   
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI布局"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 图片标签 
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                background-color: #252535;
                border: 2px solid #3a3a4e;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        self.image_label.setText("暂无图片")
        # 设置固定的默认尺寸
        self.default_size = (950, 590)  # 默认尺寸
        self.fullscreen_size = (1650, 850)  # 全屏时的尺寸
        self.image_label.setFixedSize(*self.default_size)
        self.image_label.setScaledContents(False)  
        
        layout.addWidget(self.image_label)
    
    def resizeEvent(self, event):
        """处理窗口大小变化事件"""
        super().resizeEvent(event)
        # 根据窗口大小切换预览区域的固定尺寸
        self._update_preview_size()
        # 如果有原始图片数据，重新缩放显示
        if self.original_pil_image:
            self._rescale_image()
    
    def _update_preview_size(self):
        """根据窗口大小更新预览区域的固定尺寸"""
        # 获取主窗口
        main_window = self.window()
        if main_window:
            # 检查窗口是否接近全屏或很大
            screen_geometry = main_window.screen().geometry()
            window_geometry = main_window.geometry()
            
            # 如果窗口宽度或高度超过屏幕的80%，使用大尺寸
            is_large = (window_geometry.width() > screen_geometry.width() * 0.8 or 
                       window_geometry.height() > screen_geometry.height() * 0.8)
            
            if is_large:
                self.image_label.setFixedSize(*self.fullscreen_size)
            else:
                self.image_label.setFixedSize(*self.default_size)
    
    def _rescale_image(self):
        """重新缩放图片以适应当前固定标签大小"""
        if not self.original_pil_image:
            return
        
        try:
            # 使用原始图片数据
            pil_image = self.original_pil_image.copy()
            width, height = pil_image.size
            
            # 获取当前标签的固定尺寸
            label_size = self.image_label.size()
            label_width = label_size.width() - 40   
            label_height = label_size.height() - 40   
            
            # 确保有有效的尺寸
            if label_width <= 40 or label_height <= 40:
                return
            
            # 计算缩放比例
            scale = min(label_width / width, label_height / height, 1.0)   
            
            if scale < 1.0:
                new_width = int(width * scale)
                new_height = int(height * scale)
                pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 转换为 QImage
            image_data = pil_image.tobytes("raw", "RGB")
            qimage = QImage(
                image_data,
                pil_image.width,
                pil_image.height,
                pil_image.width * 3,
                QImage.Format_RGB888
            )
            
            # 转换为 QPixmap 并显示
            self.current_pixmap = QPixmap.fromImage(qimage)
            self.image_label.setPixmap(self.current_pixmap)
            
        except Exception as e:
            print(f"重新缩放图片失败: {e}")
    
    def set_image(self, image_path: str) -> bool:

        if not image_path or not os.path.exists(image_path):
            self.clear()
            return False
        
        try:
            # 使用 PIL 加载图片
            pil_image = Image.open(image_path)
            
            # 转换为 RGB 模式
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # 保存原始图片数据
            self.original_pil_image = pil_image.copy()
            
            # 获取图片尺寸
            width, height = pil_image.size
            
            # 使用当前固定尺寸计算缩放
            label_size = self.image_label.size()
            label_width = label_size.width() - 40  
            label_height = label_size.height() - 40   
            
            # 如果标签尺寸还未确定，使用默认值
            if label_width <= 40:
                label_width = self.default_size[0] - 40  
            if label_height <= 40:
                label_height = self.default_size[1] - 40  
            
            # 计算缩放比例
            scale = min(label_width / width, label_height / height, 1.0)   
            
            if scale < 1.0:
                new_width = int(width * scale)
                new_height = int(height * scale)
                pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 转换为 QImage
            image_data = pil_image.tobytes("raw", "RGB")
            qimage = QImage(
                image_data,
                pil_image.width,
                pil_image.height,
                pil_image.width * 3,
                QImage.Format_RGB888
            )
            
            # 转换为 QPixmap 并显示
            self.current_pixmap = QPixmap.fromImage(qimage)
            self.image_label.setPixmap(self.current_pixmap)
            
            self.current_image_path = image_path
            self.image_loaded.emit(image_path)
            
            return True
            
        except Exception as e:
            print(f"加载图片失败: {e}")
            self.clear()
            return False
    
    def set_info(self, info: dict):
        # 保留方法以维持接口兼容性，但不执行任何操作
        pass
    
    def clear(self):
        """清空预览内容"""
        self.image_label.clear()
        self.image_label.setText("暂无图片")
        self.current_image_path = None
        self.current_pixmap = None
        self.original_pil_image = None
    
    def get_current_image_path(self) -> str:
        return self.current_image_path
    
    def zoom_in(self):
        """放大图片"""
        if self.current_pixmap:
            current_size = self.image_label.size()
            new_size = current_size * 1.2
            scaled_pixmap = self.current_pixmap.scaled(
                new_size,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
            self.image_label.setMinimumSize(new_size)
    
    def zoom_out(self):
        """缩小图片"""
        if self.current_pixmap:
            current_size = self.image_label.size()
            new_size = current_size * 0.8
            scaled_pixmap = self.current_pixmap.scaled(
                new_size,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
            self.image_label.setMinimumSize(new_size)
    
    def reset_zoom(self):
        """重置缩放"""
        if self.current_pixmap:
            self.image_label.setPixmap(self.current_pixmap)
            self.image_label.adjustSize()
