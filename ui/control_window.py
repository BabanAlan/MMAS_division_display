from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QFrame, QFileDialog, QMessageBox,
    QInputDialog, QComboBox, QSlider, QSplitter, QAbstractItemView,
    QLineEdit, QGroupBox
)

from core.monitor_manager import MonitorManager
from ui.display_window import DisplayWindow
from ui.styles import DARK, LIGHT


class DivisionListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked |
                             QAbstractItemView.EditTrigger.EditKeyPressed)
        self._dragged_id = None
        self._drag_scroll_direction = 0
        self._drag_scroll_speed = 0
        self._drag_scroll_timer = QTimer(self)
        self._drag_scroll_timer.setInterval(70)
        self._drag_scroll_timer.timeout.connect(self._scroll_during_drag)
        self.model().rowsMoved.connect(self._notify_order_changed)

    def startDrag(self, supportedActions):
        item = self.currentItem()
        self._dragged_id = item.data(Qt.ItemDataRole.UserRole) if item else None
        super().startDrag(supportedActions)

    def dragMoveEvent(self, event):
        super().dragMoveEvent(event)
        point = event.position()
        y = point.y()
        height = self.viewport().height()
        edge = min(64, max(36, height // 6))

        if y < edge:
            distance = max(0.0, (edge - y) / edge)
            self._drag_scroll_speed = -(2 + int(distance * 8))
            if not self._drag_scroll_timer.isActive():
                self._drag_scroll_timer.start()
        elif y > height - edge:
            distance = max(0.0, (y - (height - edge)) / edge)
            self._drag_scroll_speed = 2 + int(distance * 8)
            if not self._drag_scroll_timer.isActive():
                self._drag_scroll_timer.start()
        else:
            self._stop_drag_scroll()

    def dragLeaveEvent(self, event):
        self._stop_drag_scroll()
        super().dragLeaveEvent(event)

    def dropEvent(self, event):
        super().dropEvent(event)
        self._stop_drag_scroll()

    def _scroll_during_drag(self):
        scrollbar = self.verticalScrollBar()
        scrollbar.setValue(scrollbar.value() + self._drag_scroll_speed)

    def _stop_drag_scroll(self):
        self._drag_scroll_direction = 0
        self._drag_scroll_speed = 0
        if self._drag_scroll_timer.isActive():
            self._drag_scroll_timer.stop()

    def _notify_order_changed(self, *args):
        self.order_changed_callback() if hasattr(self, "order_changed_callback") else None


class ControlWindow(QMainWindow):
    def __init__(self, manager, settings):
        super().__init__()
        self.manager = manager
        self.settings = settings
        self.display = DisplayWindow()
        self._building_list = False

        self.setWindowTitle("Division Display — Панель управления")
        icon_path = Path(__file__).resolve().parent.parent / "icon.ico"
        self.setWindowIcon(QIcon(str(icon_path)))

        self.resize(1050, 720)
        self.setMinimumSize(820, 800)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(14)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("Division Display")
        title.setStyleSheet("font-size: 22pt; font-weight: 750;")
        subtitle = QLabel("Управление очередностью дивизионов соревнований")
        subtitle.setObjectName("muted")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()
        self.monitor_status = QLabel()
        self.monitor_status.setObjectName("muted")
        header.addWidget(self.monitor_status)
        root.addLayout(header)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter, 1)

        left = QFrame()
        left.setObjectName("panel")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(10)

        left_layout.addWidget(QLabel("СОСТОЯНИЕ ТАБЛО"))
        self.current_value = QLabel("—")
        self.current_value.setObjectName("value")
        self.current_value.setStyleSheet("color: #16a34a; font-size: 25pt; font-weight: 800;")
        self.next_value = QLabel("—")
        self.next_value.setObjectName("value")
        self.next_value.setStyleSheet("font-size: 20pt; font-weight: 700;")
        left_layout.addWidget(QLabel("ТЕКУЩИЙ ДИВИЗИОН"))
        left_layout.addWidget(self.current_value)
        left_layout.addSpacing(8)
        left_layout.addWidget(QLabel("СЛЕДУЮЩИЙ ДИВИЗИОН"))
        left_layout.addWidget(self.next_value)

        self.position_label = QLabel("")
        self.position_label.setObjectName("muted")
        left_layout.addWidget(self.position_label)

        self.next_button = QPushButton("→  Далее")
        self.next_button.setObjectName("primary")
        self.next_button.setMinimumHeight(52)
        self.next_button.clicked.connect(self.advance)
        left_layout.addWidget(self.next_button)

        self.select_button = QPushButton("Сделать выбранный текущим")
        self.select_button.clicked.connect(self.make_selected_current)
        left_layout.addWidget(self.select_button)

        left_layout.addSpacing(10)
        left_layout.addWidget(QLabel("УПРАВЛЕНИЕ СПИСКОМ"))
        import_row = QHBoxLayout()
        self.import_button = QPushButton("Импорт TXT")
        self.import_button.clicked.connect(self.import_txt)
        self.add_button = QPushButton("+ Добавить")
        self.add_button.clicked.connect(self.add_division)
        import_row.addWidget(self.import_button)
        import_row.addWidget(self.add_button)
        left_layout.addLayout(import_row)

        self.rename_button = QPushButton("Переименовать выбранный")
        self.rename_button.clicked.connect(self.rename_selected)
        self.delete_button = QPushButton("Удалить выбранный")
        self.delete_button.clicked.connect(self.delete_selected)
        left_layout.addWidget(self.rename_button)
        left_layout.addWidget(self.delete_button)

        hint = QLabel("Перетаскивайте строки, чтобы изменить порядок.\nДважды щёлкните по названию для быстрого редактирования.")
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        left_layout.addWidget(hint)
        left_layout.addStretch()
        splitter.addWidget(left)

        right = QFrame()
        right.setObjectName("panel")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(16, 16, 16, 16)
        right_layout.setSpacing(10)
        right_layout.addWidget(QLabel("СПИСОК ДИВИЗИОНОВ"))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск по списку…")
        self.search.textChanged.connect(self.filter_list)
        right_layout.addWidget(self.search)
        self.list_widget = DivisionListWidget()
        self.list_widget.itemChanged.connect(self.item_renamed)
        self.list_widget.currentItemChanged.connect(lambda *_: self.update_controls())
        self.list_widget.order_changed_callback = self.order_changed
        right_layout.addWidget(self.list_widget, 1)
        self.count_label = QLabel("")
        self.count_label.setObjectName("muted")
        right_layout.addWidget(self.count_label)
        splitter.addWidget(right)
        splitter.setSizes([390, 600])

        settings_box = QGroupBox("НАСТРОЙКИ ИНФОРМАЦИОННОГО ТАБЛО")
        settings_layout = QHBoxLayout(settings_box)

        settings_layout.addWidget(QLabel("Монитор:"))
        self.monitor_combo = QComboBox()
        self.monitor_combo.setMinimumWidth(210)
        settings_layout.addWidget(self.monitor_combo)

        self.refresh_monitors_button = QPushButton("Обновить")
        self.refresh_monitors_button.clicked.connect(self.refresh_monitors)
        settings_layout.addWidget(self.refresh_monitors_button)

        self.theme_combo = QComboBox()
        self.theme_combo.addItem("Тёмная тема", "dark")
        self.theme_combo.addItem("Светлая тема", "light")
        self.theme_combo.setCurrentIndex(0 if settings.get("theme", "light") == "dark" else 1)
        self.theme_combo.currentIndexChanged.connect(self.theme_changed)
        settings_layout.addWidget(self.theme_combo)

        settings_layout.addWidget(QLabel("Размер текста:"))
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setRange(48, 350)
        self.font_slider.setValue(int(settings.get("font_size", 110)))
        self.font_slider.valueChanged.connect(self.refresh_display)
        settings_layout.addWidget(self.font_slider, 1)
        self.font_label = QLabel(f"{self.font_slider.value()} px")
        settings_layout.addWidget(self.font_label)

        self.display_button = QPushButton("Открыть табло")
        self.display_button.clicked.connect(self.toggle_display)
        settings_layout.addWidget(self.display_button)
        root.addWidget(settings_box)

        self.refresh_monitors()
        self.rebuild_list()
        self.apply_theme()
        self.refresh_display()
        if settings.get("show_display", True) and len(MonitorManager.screens()) > 1:
            self.open_display()

        # Timer for updating the display content
        self.update_timer = QTimer(self)
        self.update_timer.setInterval(1000)  # Update every second
        self.update_timer.timeout.connect(self.update_display_content)
        self.update_timer.start()

    def apply_theme(self):
        theme = self.settings.get("theme", "light")
        self.setStyleSheet(LIGHT if theme == "light" else DARK)
        self.display.apply_theme(theme)

    def theme_changed(self):
        self.settings.set("theme", self.theme_combo.currentData())
        self.apply_theme()

    def refresh_monitors(self):
        screens = MonitorManager.screens()
        previous = int(self.settings.get("display_screen", 1))
        self.monitor_combo.blockSignals(True)
        try:
            self.monitor_combo.currentIndexChanged.disconnect(self.monitor_changed)
        except (RuntimeError, TypeError):
            pass
        self.monitor_combo.clear()
        for i, screen in enumerate(screens):
            self.monitor_combo.addItem(
                f"{i + 1}. {screen.name()} ({screen.geometry().width()}×{screen.geometry().height()})",
                i
            )
        if screens:
            index = min(previous, len(screens) - 1)
            if len(screens) > 1 and index == 0:
                index = 1
            self.monitor_combo.setCurrentIndex(index)
        self.monitor_combo.blockSignals(False)
        self.monitor_combo.currentIndexChanged.connect(self.monitor_changed)
        self.monitor_status.setText(f"Обнаружено мониторов: {len(screens)}")
        self.settings.set("display_screen", self.monitor_combo.currentData() if screens else 0)

    def monitor_changed(self):
        index = self.monitor_combo.currentData()
        if index is not None:
            self.settings.set("display_screen", index)
            if self.display.isVisible():
                self.open_display()

    def selected_screen(self):
        screens = MonitorManager.screens()
        index = self.monitor_combo.currentData()
        if not screens:
            return None
        if index is None or index >= len(screens):
            index = 0
        return screens[index]

    def open_display(self):
        screen = self.selected_screen()
        if screen is None:
            QMessageBox.warning(self, "Нет монитора", "Не удалось обнаружить экран для табло.")
            return
        self.display.show_on_screen(screen)
        self.display_button.setText("Скрыть табло")
        self.settings.set("show_display", True)
        self.refresh_display()

    def toggle_display(self):
        if self.display.isVisible():
            self.display.hide()
            self.display_button.setText("Открыть табло")
            self.settings.set("show_display", False)
        else:
            self.open_display()

    def refresh_display(self, *_):
        font_size = self.font_slider.value()
        self.font_label.setText(f"{font_size} px")
        self.current_value.setText(self.manager.current or "—")
        self.next_value.setText(self.manager.next or "—")
        if self.manager.current_index >= 0:
            self.position_label.setText(
                f"Позиция: {self.manager.current_index + 1} из {len(self.manager.divisions)}"
            )
        else:
            self.position_label.setText("Список пуст")
        self.next_button.setEnabled(self.manager.can_advance())
        self.display.set_content(self.manager.current, self.manager.next, font_size)
        self.update_controls()
        self.settings.set("font_size", font_size)

    def rebuild_list(self, select_id=None):
        self._building_list = True
        self.list_widget.clear()
        for division in self.manager.divisions:
            item = QListWidgetItem(division["name"])
            item.setData(Qt.ItemDataRole.UserRole, division["id"])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEditable | Qt.ItemFlag.ItemIsDragEnabled)
            if division["id"] == self.manager.current_id:
                item.setText(f"●  {division['name']}")
                item.setData(Qt.ItemDataRole.UserRole + 1, division["name"])
            else:
                item.setData(Qt.ItemDataRole.UserRole + 1, division["name"])
            self.list_widget.addItem(item)
        self._building_list = False
        target_id = select_id or self.manager.current_id
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == target_id:
                self.list_widget.setCurrentItem(item)
                break
        self.count_label.setText(f"Всего дивизионов: {len(self.manager.divisions)}")
        self.filter_list(self.search.text())
        self.refresh_display()

    def filter_list(self, text):
        query = text.casefold().strip()
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            name = item.data(Qt.ItemDataRole.UserRole + 1) or item.text()
            item.setHidden(query not in name.casefold())

    def item_renamed(self, item):
        if self._building_list:
            return
        division_id = item.data(Qt.ItemDataRole.UserRole)
        new_name = item.text().replace("●  ", "", 1).strip()
        if self.manager.rename(division_id, new_name):
            self.persist()
            self.rebuild_list(division_id)
        else:
            QMessageBox.warning(self, "Некорректное название", "Название дивизиона не может быть пустым.")
            self.rebuild_list(division_id)

    def order_changed(self):
        if self._building_list:
            return
        dragged_id = getattr(self.list_widget, "_dragged_id", None)
        ordered_ids = [
            self.list_widget.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self.list_widget.count())
        ]
        self.manager.reorder(ordered_ids)
        self.persist()
        self.rebuild_list(dragged_id)

    def advance(self):
        if self.manager.advance():
            self.persist()
            self.rebuild_list(self.manager.current_id)

    def make_selected_current(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        self.manager.set_current(item.data(Qt.ItemDataRole.UserRole))
        self.persist()
        self.rebuild_list(self.manager.current_id)

    def add_division(self):
        name, ok = QInputDialog.getText(self, "Добавить дивизион", "Название:")
        if ok and name.strip():
            division_id = self.manager.add(name)
            self.persist()
            self.rebuild_list(division_id)

    def rename_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        division_id = item.data(Qt.ItemDataRole.UserRole)
        old_name = item.data(Qt.ItemDataRole.UserRole + 1)
        name, ok = QInputDialog.getText(self, "Переименовать дивизион", "Название:", text=old_name)
        if ok and name.strip():
            self.manager.rename(division_id, name)
            self.persist()
            self.rebuild_list(division_id)

    def delete_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        division_id = item.data(Qt.ItemDataRole.UserRole)
        name = item.data(Qt.ItemDataRole.UserRole + 1)
        answer = QMessageBox.question(
            self, "Удаление дивизиона",
            f"Удалить дивизион «{name}»?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.manager.remove(division_id)
            self.persist()
            self.rebuild_list(self.manager.current_id)

    def import_txt(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Импорт списка дивизионов", "", "Текстовые файлы (*.txt);;Все файлы (*)"
        )
        if not path:
            return
        raw = Path(path).read_bytes()
        text = None
        for encoding in ("utf-8-sig", "utf-8", "cp1251"):
            try:
                text = raw.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            QMessageBox.critical(self, "Ошибка импорта", "Не удалось прочитать файл. Проверьте кодировку.")
            return
        names = [line.strip() for line in text.splitlines() if line.strip()]
        if not names:
            QMessageBox.information(self, "Пустой файл", "В файле не найдено ни одного названия.")
            return
        answer = QMessageBox.question(
            self, "Заменить список?",
            f"Импортировано названий: {len(names)}.\nТекущий список будет заменён. Продолжить?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.manager.replace(names)
            self.persist()
            self.rebuild_list(self.manager.current_id)

    def persist(self):
        self.settings.update_from_manager(self.manager)

    def update_controls(self):
        has_selection = self.list_widget.currentItem() is not None
        self.select_button.setEnabled(has_selection)
        self.rename_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)

    def update_display_content(self):
        # Update the display content periodically
        if self.display.isVisible():
            self.display.set_content(self.manager.current, self.manager.next, self.font_slider.value())

    def closeEvent(self, event):
        self.persist()
        self.settings.set("font_size", self.font_slider.value())
        self.display.close()
        event.accept()
