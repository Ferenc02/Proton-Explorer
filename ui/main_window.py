
from PySide6.QtCore import Qt, QUrl, QSize
from PySide6.QtGui import QDesktopServices, QAction, QIcon
from core.artwork import find_artwork

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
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
from ui.details_panel import DetailsPanel


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Proton Explorer")
        self.resize(1280, 720)

        self.prefixes = []
        self.visible_prefixes = []

        self.sort_column = 0
        self.sort_order = Qt.SortOrder.AscendingOrder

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

        header.setSectionsClickable(True)
        header.setSortIndicatorShown(True)
        header.setSortIndicator(
            self.sort_column,
            self.sort_order,
        )
        header.sectionClicked.connect(
            self.sort_games
        )

        self.table.setSortingEnabled(False)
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

        # Game details panel
        self.details = DetailsPanel(self.open_folder)

        # Resizable table and details panel
        self.splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        self.splitter.addWidget(self.table)
        self.splitter.addWidget(self.details)

        self.splitter.setStretchFactor(0, 3)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setSizes([850, 350])

        layout.addWidget(self.splitter, 1)

        self.table.itemSelectionChanged.connect(
            self.update_details
        )

        # Status bar
        self.counter = QLabel()
        self.statusBar().addWidget(self.counter)

        self.load_prefixes()

    def load_prefixes(self):
        self.details.invalidate_storage_cache()

        try:
            self.prefixes = find_prefixes()
            self.filter_games()
        except Exception as error:
            QMessageBox.critical(
                self, "Steam detection failed", str(error)
            )

    def sort_games(self, column):
        if self.sort_column == column:
            if self.sort_order == Qt.SortOrder.AscendingOrder:
                self.sort_order = Qt.SortOrder.DescendingOrder
            else:
                self.sort_order = Qt.SortOrder.AscendingOrder
        else:
            self.sort_column = column
            self.sort_order = Qt.SortOrder.AscendingOrder

        self.table.horizontalHeader().setSortIndicator(
            self.sort_column,
            self.sort_order,
        )

        self.filter_games()

    def sort_key(self, prefix):
        if self.sort_column == 0:
            return prefix["name"].casefold()

        if self.sort_column == 1:
            return int(prefix["appid"])

        if self.sort_column == 2:
            return prefix["status"].casefold()

        if self.sort_column == 3:
            return str(prefix["library"]).casefold()

        return prefix["name"].casefold()

    def filter_games(self):
        selected_path = None
        row = self.table.currentRow()

        if self.table.selectedItems() and 0 <= row < len(self.visible_prefixes):
            selected_path = self.visible_prefixes[row]["prefix"]

        query = self.search.text().strip().lower()

        self.visible_prefixes = [
            prefix for prefix in self.prefixes
            if query in prefix["name"].lower()
            or query in prefix["appid"]
        ]

        self.visible_prefixes.sort(
            key=self.sort_key,
            reverse=(
                self.sort_order
                == Qt.SortOrder.DescendingOrder
            ),
        )

        self.table.blockSignals(True)
        self.table.clearSelection()
        self.table.setCurrentCell(-1, -1)
        self.table.setRowCount(len(self.visible_prefixes))

        for row, prefix in enumerate(self.visible_prefixes):
            values = [
                prefix["name"],
                prefix["appid"],
                prefix["status"],
                str(prefix["library"]),
            ]

            for col, value in enumerate(values):
                item = QTableWidgetItem(value)

                if col == 0:
                    artwork = find_artwork(
                        prefix["appid"],
                        "header",
                        profile=prefix.get("profile"),
                    )

                    if artwork:
                        item.setIcon(QIcon(str(artwork)))
                    else:
                        item.setIcon(
                            QIcon.fromTheme("applications-games")
                        )

                self.table.setItem(row, col, item)

        for row, prefix in enumerate(self.visible_prefixes):
            if prefix["prefix"] == selected_path:
                self.table.selectRow(row)
                break

        self.table.blockSignals(False)
        self.update_details()

        self.counter.setText(
            f"Showing {len(self.visible_prefixes)} "
            f"of {len(self.prefixes)} prefixes"
        )

    def update_details(self):
        row = self.table.currentRow()

        if self.table.selectedItems() and 0 <= row < len(self.visible_prefixes):
            self.details.set_prefix(
                self.visible_prefixes[row]
            )
        else:
            self.details.clear()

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
