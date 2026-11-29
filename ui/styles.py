LIGHT = """
QWidget { background: #f3f5f8; color: #202735; font-family: 'Segoe UI'; font-size: 10pt; }
QMainWindow { background: #f3f5f8; }
QFrame#panel { background: white; border: 1px solid #dfe4ec; border-radius: 12px; }
QLabel#muted { color: #738096; }
QLabel#value { font-size: 22pt; font-weight: 700; }
QPushButton { background: #e8edf4; border: 0; border-radius: 8px; padding: 9px 14px; }
QPushButton:hover { background: #dce4ef; }
QPushButton#primary { background: #2563eb; color: white; font-weight: 600; }
QPushButton#primary:hover { background: #1d4ed8; }
QPushButton:disabled { color: #9aa4b2; background: #e9edf2; }
QLineEdit, QListWidget, QComboBox, QSpinBox { background: white; border: 1px solid #d8dee8; border-radius: 7px; padding: 7px; }
QListWidget::item { padding: 8px; border-bottom: 1px solid #edf0f4; }
QListWidget::item:selected { background: #dbeafe; color: #1e40af; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #b7c1d1; min-height: 36px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #8e9bad; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QSlider::groove:horizontal { height: 6px; background: #dce2ea; border-radius: 3px; }
QSlider::handle:horizontal { background: #2563eb; width: 16px; margin: -5px 0; border-radius: 8px; }
"""

DARK = """
QWidget { background: #171b23; color: #e8edf5; font-family: 'Segoe UI'; font-size: 10pt; }
QMainWindow { background: #171b23; }
QFrame#panel { background: #202632; border: 1px solid #303a49; border-radius: 12px; }
QLabel#muted { color: #9aa7ba; }
QLabel#value { font-size: 22pt; font-weight: 700; }
QPushButton { background: #303a49; border: 0; border-radius: 8px; padding: 9px 14px; color: #edf2f8; }
QPushButton:hover { background: #3b485b; }
QPushButton#primary { background: #2563eb; color: white; font-weight: 600; }
QPushButton#primary:hover { background: #1d4ed8; }
QPushButton:disabled { color: #738096; background: #252d39; }
QLineEdit, QListWidget, QComboBox, QSpinBox { background: #252d39; border: 1px solid #3a4657; border-radius: 7px; padding: 7px; color: #edf2f8; }
QListWidget::item { padding: 8px; border-bottom: 1px solid #303a49; }
QListWidget::item:selected { background: #1e3a65; color: white; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #526176; min-height: 36px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #718198; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QSlider::groove:horizontal { height: 6px; background: #3a4657; border-radius: 3px; }
QSlider::handle:horizontal { background: #60a5fa; width: 16px; margin: -5px 0; border-radius: 8px; }
"""
