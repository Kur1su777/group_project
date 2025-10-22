#优化历史面板性能,就是加快历史记录管理器的读取速度
import os
import hashlib
from pathlib import Path
from PySide6.QtGui import QPixmap
from PIL import Image


class ThumbnailCache:#缩略图缓存管理器
    def __init__(self, cache_dir: str = ".cache/thumbnails", thumbnail_size: tuple = (200, 200)):
        self.cache_dir = Path(cache_dir)
        self.thumbnail_size = thumbnail_size
        self.memory_cache = {}  # 内存缓存
        
        # 创建缓存目录
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def get_cache_key(self, image_path: str) -> str:

        try:
            mtime = os.path.getmtime(image_path)
            key_str = f"{image_path}_{mtime}"
        except:
            key_str = image_path
        
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get_cache_path(self, cache_key: str) -> Path:

        return self.cache_dir / f"{cache_key}.png"
    
    def get_thumbnail(self, image_path: str) -> QPixmap:
        if not os.path.exists(image_path):
            return None
        
        cache_key = self.get_cache_key(image_path)
        
        #检查内存缓存
        if cache_key in self.memory_cache:
            return self.memory_cache[cache_key]
        
        #检查磁盘缓存
        cache_path = self.get_cache_path(cache_key)
        if cache_path.exists():
            try:
                pixmap = QPixmap(str(cache_path))
                if not pixmap.isNull():
                    #加载到内存缓存
                    self.memory_cache[cache_key] = pixmap
                    return pixmap
            except Exception as e:
                print(f"加载缓存缩略图失败: {e}")
        
        # 生成新缩略图
        pixmap = self.create_thumbnail(image_path)
        if pixmap:
            # 保存到磁盘缓存
            try:
                pixmap.save(str(cache_path), "PNG")
            except Exception as e:
                print(f"保存缩略图缓存失败: {e}")
            
            # 保存到内存缓存
            self.memory_cache[cache_key] = pixmap
        
        return pixmap
    
    def create_thumbnail(self, image_path: str) -> QPixmap:

        try:
            from PySide6.QtGui import QImage
            
            # 使用 PIL 加载图片
            pil_image = Image.open(image_path)
            
            # 转换为 RGB 模式
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            # 创建缩略图
            pil_image.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)
            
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
    
    def clear_memory_cache(self):
        self.memory_cache.clear()
    
    def clear_disk_cache(self):
        try:
            for cache_file in self.cache_dir.glob("*.png"):
                cache_file.unlink()
        except Exception as e:
            print(f"清空磁盘缓存失败: {e}")
    
    def clear_all_cache(self):
        self.clear_memory_cache()
        self.clear_disk_cache()
    
    def get_cache_size(self) -> int:
        total_size = 0
        try:
            for cache_file in self.cache_dir.glob("*.png"):
                total_size += cache_file.stat().st_size
        except Exception as e:
            print(f"计算缓存大小失败: {e}")
        
        return total_size
