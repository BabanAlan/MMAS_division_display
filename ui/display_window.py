from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QFrame


class DisplayWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Division Display — Табло")
        icon_path = Path(__file__).resolve().parent.parent / "icon.ico"
        self.setWindowIcon(QIcon(str(icon_path)))
        self.setWindowFlags(Qt.WindowType.Window)

        self.current_label = QLabel("ОЖИДАНИЕ")
        self.next_label = QLabel("—")
        self.current_caption = QLabel("ТЕКУЩИЙ ДИВИЗИОН")
        self.next_caption = QLabel("СЛЕДУЮЩИЙ ДИВИЗИОН")
        self.footer = QLabel("DIVISION DISPLAY")
        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.Shape.HLine)

        for label in (self.current_label, self.next_label,
                      self.current_caption, self.next_caption, self.footer):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(0)
        layout.addStretch(2)
        layout.addWidget(self.current_caption)
        layout.addSpacing(12)
        layout.addWidget(self.current_label, 5)
        layout.addSpacing(18)
        layout.addWidget(self.separator)
        layout.addSpacing(18)
        layout.addWidget(self.next_caption)
        layout.addSpacing(10)
        layout.addWidget(self.next_label, 3)
        layout.addStretch(2)
        layout.addWidget(self.footer)

        self._theme = "light"
        self._font_size = 110
        self.apply_theme("light")
        self.set_content("", "", 110)

    def apply_theme(self, theme):
        self._theme = theme
        if theme == "light":
            self.setStyleSheet("background: #f7f8fa;")
            self.separator.setStyleSheet("background: #d7dce5; max-height: 2px;")
            self.footer.setStyleSheet("color: #98a2b3; font-size: 1.5vh; letter-spacing: 3px;")
        else:
            self.setStyleSheet("background: #080b11;")
            self.separator.setStyleSheet("background: #343b48; max-height: 2px;")
            self.footer.setStyleSheet("color: #596273; font-size: 1.5vh; letter-spacing: 3px;")
        self._update_caption_styles()
        self._update_value_styles()

    def _update_caption_styles(self):
        if self._theme == "light":
            current_color, next_color = "#667085", "#667085"
        else:
            current_color, next_color = "#9299a6", "#9299a6"
        height = max(1, self.height())
        current_size = max(24, int(height * 0.033))
        next_size = max(24, int(height * 0.03))
        self.current_caption.setStyleSheet(
            f"color: {current_color}; font-size: {current_size}px; font-weight: 600; letter-spacing: 3px;"
        )
        self.next_caption.setStyleSheet(
            f"color: {next_color}; font-size: {next_size}px; font-weight: 600; letter-spacing: 3px;"
        )

    def _update_value_styles(self):
        if self._theme == "light":
            current_color, next_color = "#111827", "#667085"
        else:
            current_color, next_color = "#ffffff", "#aeb6c4"
        self.current_label.setStyleSheet(
            f"color: {current_color}; font-weight: 800; font-size: {self._font_size}px;"
        )
        self.next_label.setStyleSheet(
            f"color: {next_color}; font-weight: 700; font-size: {max(24, int(self._font_size * 0.55))}px;"
        )

    def set_content(self, current, next_division, font_size):
        self.current_label.setText(current or "ОЖИДАНИЕ")
        self.next_label.setText(next_division or "—")
        self._font_size = int(font_size)
        self._update_value_styles()

    def show_on_screen(self, screen):
        if screen is None:
            return
        self.setGeometry(screen.geometry())
        self.showFullScreen()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_caption_styles()
