
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFormLayout,
)

from core.artwork import find_artwork


class DetailsPanel(QWidget):
    def __init__(self, open_folder):
        super().__init__()

        self.prefix = None
        self.open_folder = open_folder

        self.setMinimumWidth(280)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 8, 8, 8)
        layout.setSpacing(12)

        # Game artwork
        self.artwork = QLabel()
        self.artwork.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.artwork.setFixedHeight(150)
        layout.addWidget(self.artwork)

        # Game title
        self.title = QLabel("Select a game")
        self.title.setWordWrap(True)
        self.title.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )
        layout.addWidget(self.title)

        # Game information
        form = QFormLayout()

        self.appid = QLabel("-")
        self.status = QLabel("-")
        self.proton = QLabel("-")
        self.size = QLabel("-")

        form.addRow("AppID:", self.appid)
        form.addRow("Status:", self.status)
        form.addRow("Proton:", self.proton)
        form.addRow("Prefix size:", self.size)

        layout.addLayout(form)

        # Prefix path
        layout.addWidget(QLabel("Prefix location"))

        self.path = QLabel("-")
        self.path.setWordWrap(True)
        self.path.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(self.path)

        # Quick actions
        self.buttons = []

        actions = [
            ("Open compatdata", "compatdata"),
            ("Open prefix", "prefix"),
            ("Open C: drive", "drive_c"),
        ]

        for label, key in actions:
            button = QPushButton(label)
            button.clicked.connect(
                lambda checked=False, k=key:
                self.open_selected(k)
            )
            layout.addWidget(button)
            self.buttons.append(button)

        copy_button = QPushButton("Copy prefix path")
        copy_button.clicked.connect(self.copy_path)
        layout.addWidget(copy_button)
        self.buttons.append(copy_button)

        layout.addStretch()

        self.clear()

    def set_prefix(self, prefix):
        self.prefix = prefix

        self.title.setText(prefix["name"])
        self.appid.setText(prefix["appid"])

        self.status.setText(
            "Installed" if prefix["installed"]
            else "Unidentified"
        )

        self.path.setText(str(prefix["prefix"]))

        self.proton.setText("Not detected")
        self.size.setText("Not calculated")

        artwork = find_artwork(
            prefix["appid"], "hero"
        )

        self.artwork.clear()

        if artwork:
            pixmap = QPixmap(str(artwork))

            if not pixmap.isNull():
                self.artwork.setPixmap(
                    pixmap.scaled(
                        280,
                        150,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )

        for button in self.buttons:
            button.setEnabled(True)

    def open_selected(self, key):
        if self.prefix:
            self.open_folder(self.prefix[key])

    def copy_path(self):
        if self.prefix:
            QApplication.clipboard().setText(
                str(self.prefix["prefix"])
            )

    def clear(self):
        self.prefix = None
        self.artwork.clear()
        self.title.setText("Select a game")
        self.appid.setText("-")
        self.status.setText("-")
        self.proton.setText("-")
        self.size.setText("-")
        self.path.setText("-")

        for button in self.buttons:
            button.setEnabled(False)
