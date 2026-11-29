from PySide6.QtGui import QGuiApplication


class MonitorManager:
    @staticmethod
    def screens():
        return QGuiApplication.screens()

    @staticmethod
    def screen_names():
        return [
            f"{i + 1}. {screen.name()} ({screen.geometry().width()}×{screen.geometry().height()})"
            for i, screen in enumerate(QGuiApplication.screens())
        ]
