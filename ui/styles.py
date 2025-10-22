#深色主题样式定义
COLORS = {
    # 背景色
    'bg_primary': '#1e1e2e',
    'bg_secondary': '#2a2a3e',
    'bg_card': '#252535',
    'bg_hover': '#2f2f45',
    
    # 边框
    'border': '#3a3a4e',
    'border_focus': '#5865f2',
    
    # 强调色
    'primary': '#5865f2',
    'primary_hover': '#4752c4',
    'primary_pressed': '#3c44a8',
    'success': '#43b581',
    'warning': '#faa61a',
    'error': '#f04747',
    
    # 文字颜色
    'text_primary': '#ffffff',
    'text_secondary': '#b9bbbe',
    'text_disabled': '#72767d',
    'text_placeholder': '#6c6c7e',
}


def get_dark_theme_stylesheet() -> str:
    return f"""
    /* ========== 全局样式 ========== */
    QWidget {{
        background-color: {COLORS['bg_primary']};
        color: {COLORS['text_primary']};
        font-family: "Microsoft YaHei UI", "Segoe UI", Arial, sans-serif;
        font-size: 14px;
    }}
    
    /* ========== 主窗口 ========== */
    QMainWindow {{
        background-color: {COLORS['bg_primary']};
    }}
    
    /* ========== 按钮样式 ========== */
    QPushButton {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['border']};
        border-radius: 6px;
        padding: 8px 16px;
        font-weight: 500;
        min-height: 32px;
    }}
    
    QPushButton:hover {{
        background-color: {COLORS['bg_hover']};
        border-color: {COLORS['border_focus']};
    }}
    
    QPushButton:pressed {{
        background-color: {COLORS['bg_card']};
    }}
    
    QPushButton:disabled {{
        background-color: {COLORS['bg_card']};
        color: {COLORS['text_disabled']};
        border-color: {COLORS['border']};
    }}
    
    /* 主要操作按钮 */
    QPushButton#primaryButton {{
        background-color: {COLORS['primary']};
        color: {COLORS['text_primary']};
        border: none;
        font-weight: 600;
    }}
    
    QPushButton#primaryButton:hover {{
        background-color: {COLORS['primary_hover']};
    }}
    
    QPushButton#primaryButton:pressed {{
        background-color: {COLORS['primary_pressed']};
    }}
    
    QPushButton#primaryButton:disabled {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_disabled']};
    }}
    
    /* 成功按钮 */
    QPushButton#successButton {{
        background-color: {COLORS['success']};
        color: {COLORS['text_primary']};
        border: none;
    }}
    
    QPushButton#successButton:hover {{
        background-color: #3aa872;
    }}
    
    QPushButton#successButton:pressed {{
        background-color: {COLORS['success']};
    }}
    
    /* 危险按钮 */
    QPushButton#dangerButton {{
        background-color: {COLORS['error']};
        color: {COLORS['text_primary']};
        border: none;
    }}
    
    QPushButton#dangerButton:hover {{
        background-color: #d84040;
    }}
    
    QPushButton#dangerButton:pressed {{
        background-color: {COLORS['error']};
    }}
    
    /* ========== 输入框样式 ========== */
    QLineEdit {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 2px solid {COLORS['border']};
        border-radius: 6px;
        padding: 8px 12px;
        selection-background-color: {COLORS['primary']};
    }}
    
    QLineEdit:focus {{
        border-color: {COLORS['border_focus']};
        background-color: {COLORS['bg_hover']};
    }}
    
    QLineEdit:disabled {{
        background-color: {COLORS['bg_card']};
        color: {COLORS['text_disabled']};
    }}
    
    /* ========== 文本编辑框样式 ========== */
    QTextEdit {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 2px solid {COLORS['border']};
        border-radius: 6px;
        padding: 8px;
        selection-background-color: {COLORS['primary']};
    }}
    
    QTextEdit:focus {{
        border-color: {COLORS['border_focus']};
        background-color: {COLORS['bg_hover']};
    }}
    
    QPlainTextEdit {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 2px solid {COLORS['border']};
        border-radius: 6px;
        padding: 8px;
        selection-background-color: {COLORS['primary']};
    }}
    
    QPlainTextEdit:focus {{
        border-color: {COLORS['border_focus']};
        background-color: {COLORS['bg_hover']};
    }}
    
    /* ========== 下拉框样式 ========== */
    QComboBox {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 2px solid {COLORS['border']};
        border-radius: 6px;
        padding: 8px 12px;
        min-height: 32px;
    }}
    
    QComboBox:hover {{
        border-color: {COLORS['border_focus']};
    }}
    
    QComboBox:focus {{
        border-color: {COLORS['border_focus']};
    }}
    
    QComboBox::drop-down {{
        border: none;
        width: 30px;
    }}
    
    QComboBox::down-arrow {{
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid {COLORS['text_secondary']};
        margin-right: 8px;
    }}
    
    QComboBox QAbstractItemView {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['border']};
        selection-background-color: {COLORS['primary']};
        selection-color: {COLORS['text_primary']};
        outline: none;
    }}
    
    /* ========== 复选框样式 ========== */
    QCheckBox {{
        color: {COLORS['text_primary']};
        spacing: 8px;
    }}
    
    QCheckBox::indicator {{
        width: 20px;
        height: 20px;
        border: 2px solid {COLORS['border']};
        border-radius: 4px;
        background-color: {COLORS['bg_secondary']};
    }}
    
    QCheckBox::indicator:hover {{
        border-color: {COLORS['border_focus']};
    }}
    
    QCheckBox::indicator:checked {{
        background-color: {COLORS['primary']};
        border-color: {COLORS['primary']};
        image: none;
    }}
    
    QCheckBox::indicator:checked::after {{
        content: "✓";
    }}
    
    /* ========== 标签样式 ========== */
    QLabel {{
        color: {COLORS['text_primary']};
        background-color: transparent;
    }}
    
    QLabel#secondaryLabel {{
        color: {COLORS['text_secondary']};
    }}
    
    QLabel#titleLabel {{
        font-size: 18px;
        font-weight: 600;
        color: {COLORS['text_primary']};
    }}
    
    /* ========== 分组框样式 ========== */
    QGroupBox {{
        background-color: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        border-radius: 8px;
        margin-top: 12px;
        padding-top: 12px;
        font-weight: 600;
    }}
    
    QGroupBox::title {{
        color: {COLORS['text_primary']};
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 0 8px;
        margin-left: 8px;
    }}
    
    /* ========== 滚动条样式 ========== */
    QScrollBar:vertical {{
        background-color: {COLORS['bg_primary']};
        width: 12px;
        border-radius: 6px;
    }}
    
    QScrollBar::handle:vertical {{
        background-color: {COLORS['bg_hover']};
        border-radius: 6px;
        min-height: 30px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background-color: {COLORS['border']};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    
    QScrollBar:horizontal {{
        background-color: {COLORS['bg_primary']};
        height: 12px;
        border-radius: 6px;
    }}
    
    QScrollBar::handle:horizontal {{
        background-color: {COLORS['bg_hover']};
        border-radius: 6px;
        min-width: 30px;
    }}
    
    QScrollBar::handle:horizontal:hover {{
        background-color: {COLORS['border']};
    }}
    
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
    
    /* ========== 滚动区域样式 ========== */
    QScrollArea {{
        background-color: transparent;
        border: none;
    }}
    
    /* ========== 进度条样式 ========== */
    QProgressBar {{
        background-color: {COLORS['bg_secondary']};
        border: 1px solid {COLORS['border']};
        border-radius: 6px;
        text-align: center;
        color: {COLORS['text_primary']};
        height: 24px;
    }}
    
    QProgressBar::chunk {{
        background-color: qlineargradient(
            x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 {COLORS['primary']},
            stop: 1 {COLORS['primary_hover']}
        );
        border-radius: 5px;
    }}
    
    /* ========== 状态栏样式 ========== */
    QStatusBar {{
        background-color: {COLORS['bg_card']};
        color: {COLORS['text_secondary']};
        border-top: 1px solid {COLORS['border']};
    }}
    
    /* ========== 菜单栏样式 ========== */
    QMenuBar {{
        background-color: {COLORS['bg_primary']};
        color: {COLORS['text_primary']};
        border-bottom: 1px solid {COLORS['border']};
    }}
    
    QMenuBar::item {{
        padding: 8px 12px;
        background-color: transparent;
    }}
    
    QMenuBar::item:selected {{
        background-color: {COLORS['bg_hover']};
    }}
    
    QMenu {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['border']};
        border-radius: 6px;
        padding: 4px;
    }}
    
    QMenu::item {{
        padding: 8px 24px;
        border-radius: 4px;
    }}
    
    QMenu::item:selected {{
        background-color: {COLORS['primary']};
    }}
    
    /* ========== 对话框样式 ========== */
    QDialog {{
        background-color: {COLORS['bg_primary']};
    }}
    
    /* ========== 工具提示样式 ========== */
    QToolTip {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['border']};
        border-radius: 4px;
        padding: 6px 10px;
    }}
    
    /* ========== 分隔线样式 ========== */
    QFrame[frameShape="4"], QFrame[frameShape="5"] {{
        background-color: {COLORS['border']};
        border: none;
    }}
    
    /* ========== 标签页样式 ========== */
    QTabWidget::pane {{
        background-color: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        border-radius: 6px;
    }}
    
    QTabBar::tab {{
        background-color: {COLORS['bg_secondary']};
        color: {COLORS['text_secondary']};
        border: 1px solid {COLORS['border']};
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        padding: 8px 16px;
        margin-right: 2px;
    }}
    
    QTabBar::tab:selected {{
        background-color: {COLORS['bg_card']};
        color: {COLORS['text_primary']};
    }}
    
    QTabBar::tab:hover {{
        background-color: {COLORS['bg_hover']};
    }}
    """
