
import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Proton Explorer")
    app.setApplicationVersion("0.2.0")
    app.setDesktopFileName("proton-explorer")

    icon_path = Path(__file__).resolve().parent / "assets/proton-explorer.svg"
    app.setWindowIcon(QIcon(str(icon_path)))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
