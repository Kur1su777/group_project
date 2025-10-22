#基于通义千问的AI图像生成器，文件入口，点击运行

import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from core.config_manager import ConfigManager
from core.history_manager import HistoryManager
from ui.main_window import MainWindow


def main():
    # 创建应用程序实例
    app = QApplication(sys.argv)
    app.setApplicationName("AI 图像生成器")
    app.setOrganizationName("QwenImageGenerator")
    
    # 这里设置高DPI
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    try:
        #初始化配置管理器
        config_manager = ConfigManager("config.json")
        print("✓ 配置管理器初始化成功")
        
        #初始化历史记录管理器
        history_manager = HistoryManager("history.json")
        print("✓ 历史记录管理器初始化成功")
        
        #确保输出目录存在
        save_dir = config_manager.get("save_dir", "./outputs")
        os.makedirs(save_dir, exist_ok=True)
        print(f"✓ 输出目录: {save_dir}")
        
        #创建并显示主窗口
        main_window = MainWindow(config_manager, history_manager)
        main_window.show()
        print("✓ 主窗口启动成功")
        
        print("\n" + "="*50)
        print("通AI 图像生成器已启动")
        print("="*50 + "\n")

        sys.exit(app.exec())
        
    except Exception as e:
        print(f"✗ 应用程序启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
