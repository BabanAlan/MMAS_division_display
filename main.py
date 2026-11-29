import sys
from pathlib import Path
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from core.settings_manager import SettingsManager
from core.division_manager import DivisionManager
from ui.control_window import ControlWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Division Display")
    app.setOrganizationName("DivisionDisplay")

    # Set the application icon
    app.setWindowIcon(QIcon(str(Path(__file__).resolve().parent / "icon.ico")))

    settings = SettingsManager()
    manager = DivisionManager(settings.load_divisions(), settings.load_current_id())

    window = ControlWindow(manager, settings)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
