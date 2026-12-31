import ctypes
import sys


def enable_dpi_awareness() -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        except (AttributeError, OSError):
            pass


def main() -> int:
    enable_dpi_awareness()
    from PySide6.QtWidgets import QApplication, QMessageBox
    from .theme import app_icon
    from .ui import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("连点器")
    app.setWindowIcon(app_icon())
    if sys.platform != "win32":
        QMessageBox.warning(None, "平台提示", "桌面输入功能需要 Windows 10 或 11。")
        return 1
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
