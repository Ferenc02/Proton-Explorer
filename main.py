
import sys

from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Proton Explorer")
    app.setApplicationVersion("0.1.0")
    app.setDesktopFileName("proton-explorer")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
