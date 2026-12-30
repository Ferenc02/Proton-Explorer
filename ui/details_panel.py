
from PySide6.QtCore import Qt, QThreadPool, QTimer, Slot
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
from core.proton import get_proton_info
from core.storage import format_size
from ui.workers import StorageWorker


class DetailsPanel(QWidget):
    def __init__(self, open_folder):
        super().__init__()

        self.prefix = None
        self.open_folder = open_folder

        self.storage_cache = {}
        self.storage_request = 0

        self.thread_pool = QThreadPool(self)
        self.thread_pool.setMaxThreadCount(2)

        self.storage_timer = QTimer(self)
        self.storage_timer.setSingleShot(True)
        self.storage_timer.setInterval(250)
        self.storage_timer.timeout.connect(
            self.calculate_storage
        )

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
        self.game_type = QLabel("-")
        self.executable = QLabel("-")
        self.executable.setWordWrap(True)
        self.executable.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.proton = QLabel("-")
        self.proton.setWordWrap(True)
        self.proton_source = QLabel("-")
        self.recorded_tool = QLabel("-")
        self.recorded_tool.setWordWrap(True)
        self.prefix_version = QLabel("-")
        self.size = QLabel("-")
        self.compatdata_size = QLabel("-")

        form.addRow("AppID:", self.appid)
        form.addRow("Status:", self.status)
        form.addRow("Type:", self.game_type)
        form.addRow("Configured tool:", self.proton)
        form.addRow("Recorded tool:", self.recorded_tool)
        form.addRow("Source:", self.proton_source)
        form.addRow("Prefix version:", self.prefix_version)
        form.addRow("Prefix size:", self.size)
        form.addRow("Compatdata size:", self.compatdata_size)

        self.executable_label = QLabel("Executable:")
        form.addRow(self.executable_label, self.executable)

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

        self.status.setText(prefix["status"])

        types = {
            "steam": "Steam game",
            "non-steam": "Non-Steam game",
            "unknown": "Unidentified",
        }

        self.game_type.setText(
            types.get(prefix["type"], "Unknown")
        )

        is_shortcut = prefix["type"] == "non-steam"

        self.executable_label.setVisible(is_shortcut)
        self.executable.setVisible(is_shortcut)
        self.executable.setText(
            prefix.get("exe") or "-"
        )

        self.path.setText(str(prefix["prefix"]))

        info = get_proton_info(prefix)

        self.proton.setText(info["tool"])
        self.recorded_tool.setText(info["recorded_tool"])
        self.proton_source.setText(info["source"])
        self.prefix_version.setText(info["prefix_version"])
        self.storage_request += 1
        self.storage_timer.stop()

        key = str(prefix["prefix"])

        if key in self.storage_cache:
            self.show_storage(self.storage_cache[key])
        else:
            self.size.setText("Calculating...")
            self.compatdata_size.setText("Calculating...")
            self.storage_timer.start()

        artwork = find_artwork(
            prefix["appid"],
            "hero",
            profile=prefix.get("profile"),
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

    def calculate_storage(self):
        if not self.prefix:
            return

        self.thread_pool.clear()

        worker = StorageWorker(
            self.storage_request,
            self.prefix.copy(),
        )

        worker.signals.finished.connect(
            self.storage_finished
        )

        worker.signals.error.connect(
            self.storage_error
        )

        self.thread_pool.start(worker)

    @Slot(int, object, object)
    def storage_finished(self, request_id, key, result):
        if request_id != self.storage_request:
            return

        self.storage_cache[key] = result
        self.show_storage(result)

    @Slot(int, object, str)
    def storage_error(self, request_id, key, error):
        if request_id != self.storage_request:
            return

        self.size.setText("Unavailable")
        self.compatdata_size.setText("Unavailable")

        self.size.setToolTip(error)
        self.compatdata_size.setToolTip(error)

    def show_storage(self, result):
        self.size.setToolTip("")
        self.compatdata_size.setToolTip("")

        self.size.setText(
            format_size(result["prefix_size"])
        )

        self.compatdata_size.setText(
            format_size(result["compatdata_size"])
        )

    def invalidate_storage_cache(self):
        self.storage_request += 1
        self.storage_timer.stop()
        self.thread_pool.clear()
        self.storage_cache.clear()

    def open_selected(self, key):
        if self.prefix:
            self.open_folder(self.prefix[key])

    def copy_path(self):
        if self.prefix:
            QApplication.clipboard().setText(
                str(self.prefix["prefix"])
            )

    def clear(self):
        self.storage_request += 1
        self.storage_timer.stop()
        self.thread_pool.clear()
        self.prefix = None
        self.artwork.clear()
        self.title.setText("Select a game")
        self.appid.setText("-")
        self.status.setText("-")
        self.game_type.setText("-")
        self.executable.setText("-")
        self.executable.hide()
        self.executable_label.hide()
        self.proton.setText("-")
        self.recorded_tool.setText("-")
        self.proton_source.setText("-")
        self.prefix_version.setText("-")
        self.size.setText("-")
        self.compatdata_size.setText("-")
        self.size.setToolTip("")
        self.compatdata_size.setToolTip("")
        self.path.setText("-")

        for button in self.buttons:
            button.setEnabled(False)
