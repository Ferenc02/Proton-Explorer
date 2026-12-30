
from PySide6.QtCore import Qt, QUrl, QSize
from PySide6.QtGui import QDesktopServices, QAction, QIcon
from core.artwork import find_artwork

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QLabel,
    QMenu,
    QMessageBox,
)

from core.prefixes import find_prefixes


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Proton Explorer")
        self.resize(1000, 600)

        self.prefixes = []
        self.visible_prefixes = []

        container = QWidget()
        self.setCentralWidget(container)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Search bar
        toolbar = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search games or AppID...")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.filter_games)

        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.load_prefixes)

        toolbar.addWidget(self.search)
        toolbar.addWidget(refresh)

        layout.addLayout(toolbar)

        # Game table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "Game",
            "AppID",
            "Status",
            "Steam Library",
        ])

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)
        self.table.setIconSize(QSize(120, 56))
        self.table.verticalHeader().setDefaultSectionSize(68)
        self.table.setShowGrid(False)

        self.table.verticalHeader().hide()

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )

        self.table.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )
        self.table.customContextMenuRequested.connect(
            self.show_context_menu
        )
        self.table.cellDoubleClicked.connect(
            lambda row, col: self.open_folder(
                self.visible_prefixes[row]["prefix"]
            )
        )

        layout.addWidget(self.table)

        # Folder buttons
        buttons = QHBoxLayout()

        for label, key in [
            ("Open compatdata", "compatdata"),
            ("Open prefix", "prefix"),
            ("Open C: drive", "drive_c"),
        ]:
            button = QPushButton(label)
            button.clicked.connect(
                lambda checked=False, k=key: self.open_selected(k)
            )
            buttons.addWidget(button)

        buttons.addStretch()
        layout.addLayout(buttons)

        # Status bar
        self.counter = QLabel()
        self.statusBar().addWidget(self.counter)

        self.load_prefixes()

    def load_prefixes(self):
        try:
            self.prefixes = find_prefixes()
            self.filter_games()
        except Exception as error:
            QMessageBox.critical(
                self, "Steam detection failed", str(error)
            )

    def filter_games(self):
        query = self.search.text().strip().lower()

        self.visible_prefixes = [
            prefix for prefix in self.prefixes
            if query in prefix["name"].lower()
            or query in prefix["appid"]
        ]

        self.table.setRowCount(len(self.visible_prefixes))

        for row, prefix in enumerate(self.visible_prefixes):
            values = [
                prefix["name"],
                prefix["appid"],
                "Installed" if prefix["installed"]
                else "Unidentified",
                str(prefix["library"]),
            ]

            for col, value in enumerate(values):
                item = QTableWidgetItem(value)

                if col == 0:
                    artwork = find_artwork(
                        prefix["appid"], "header"
                    )

                    if artwork:
                        item.setIcon(QIcon(str(artwork)))
                    else:
                        item.setIcon(
                            QIcon.fromTheme("applications-games")
                        )

                self.table.setItem(row, col, item)

        self.counter.setText(
            f"Showing {len(self.visible_prefixes)} "
            f"of {len(self.prefixes)} prefixes"
        )

    def open_folder(self, path):
        if not path.is_dir():
            QMessageBox.warning(
                self, "Folder not found", str(path)
            )
            return

        if not QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(path))
        ):
            QMessageBox.warning(
                self, "Unable to open folder", str(path)
            )

    def open_selected(self, key):
        row = self.table.currentRow()

        if row >= 0:
            self.open_folder(
                self.visible_prefixes[row][key]
            )

    def show_context_menu(self, position):
        row = self.table.rowAt(position.y())

        if row < 0:
            return

        self.table.selectRow(row)
        prefix = self.visible_prefixes[row]

        menu = QMenu(self)

        for label, key in [
            ("Open compatdata", "compatdata"),
            ("Open Proton prefix", "prefix"),
            ("Open C: drive", "drive_c"),
        ]:
            action = QAction(label, self)
            action.triggered.connect(
                lambda checked=False, k=key:
                self.open_folder(prefix[k])
            )
            menu.addAction(action)

        menu.addSeparator()

        copy_path = menu.addAction("Copy prefix path")
        copy_path.triggered.connect(
            lambda: QApplication.clipboard().setText(
                str(prefix["prefix"])
            )
        )

        copy_appid = menu.addAction("Copy AppID")
        copy_appid.triggered.connect(
            lambda: QApplication.clipboard().setText(
                prefix["appid"]
            )
        )

        menu.exec(
            self.table.viewport().mapToGlobal(position)
        )
