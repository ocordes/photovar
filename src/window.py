"""Main window of photovar.

Layout: menu bar and status bar around a horizontal splitter. The left side is a
three-column file table ("Name", "List", "Anchor"); the right side is a tab widget
with the "General" and "Stars" pages. Both pages start empty.
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import (
    QAction,
    QColor,
    QIcon,
    QKeySequence,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QFileDialog,
    QHeaderView,
    QMainWindow,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

COLUMNS = ("Name", "List", "Anchor")
COL_NAME, COL_LIST, COL_ANCHOR = range(len(COLUMNS))


def check_icon(size: int = 16) -> QIcon:
    """Green checkmark drawn in code, so the project needs no binary assets."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(
        QPen(
            QColor("#2e9e44"),
            2.0,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    stroke = QPainterPath()
    stroke.moveTo(size * 0.22, size * 0.52)
    stroke.lineTo(size * 0.42, size * 0.74)
    stroke.lineTo(size * 0.80, size * 0.26)
    painter.drawPath(stroke)
    painter.end()

    return QIcon(pixmap)


class FileTable(QTableWidget):
    """Left panel: filenames plus the optional List/Anchor checkmarks."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(0, len(COLUMNS), parent)
        self._check_icon = check_icon()

        self.setHorizontalHeaderLabels(list(COLUMNS))
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.setWordWrap(False)

        header = self.horizontalHeader()
        header.setSectionResizeMode(COL_NAME, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(COL_LIST, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(COL_ANCHOR, QHeaderView.ResizeMode.Fixed)
        self.setColumnWidth(COL_LIST, 64)
        self.setColumnWidth(COL_ANCHOR, 72)

    def add_files(self, paths: list[str]) -> int:
        """Append files that are not listed yet and return how many were added."""
        known = {self.path_at(row) for row in range(self.rowCount())}
        added = 0
        for raw in paths:
            path = Path(raw)
            if str(path) in known:
                continue
            row = self.rowCount()
            self.insertRow(row)

            name_item = QTableWidgetItem(path.name)
            name_item.setData(Qt.ItemDataRole.UserRole, str(path))
            name_item.setToolTip(str(path))
            self.setItem(row, COL_NAME, name_item)
            self.setItem(row, COL_LIST, QTableWidgetItem(""))
            self.setItem(row, COL_ANCHOR, QTableWidgetItem(""))

            known.add(str(path))
            added += 1
        return added

    def path_at(self, row: int) -> str:
        item = self.item(row, COL_NAME)
        if item is None:
            return ""
        return str(item.data(Qt.ItemDataRole.UserRole) or "")

    def set_mark(self, row: int, column: int, marked: bool) -> None:
        """Show or clear the green checkmark in a List/Anchor cell."""
        item = self.item(row, column)
        if item is None:
            item = QTableWidgetItem("")
            self.setItem(row, column, item)
        item.setIcon(self._check_icon if marked else QIcon())
        item.setData(Qt.ItemDataRole.UserRole, marked)

    def is_marked(self, row: int, column: int) -> bool:
        item = self.item(row, column)
        return bool(item is not None and item.data(Qt.ItemDataRole.UserRole))


class MainWindow(QMainWindow):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("photovar")
        self.resize(1000, 620)

        self._build_menus()
        self._build_central_widget()
        self.statusBar().showMessage("Ready")

    def _build_menus(self) -> None:
        menu_bar = self.menuBar()
        # macOS moves menus into the screen-wide system bar by default; a script
        # started from the terminal then shows no menu at all. Keep the menu bar
        # inside the window on every platform.
        menu_bar.setNativeMenuBar(False)

        file_menu = menu_bar.addMenu("&File")

        open_action = QAction("&Open Files...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_files)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        quit_action = QAction("&Quit", self)
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

    def _build_central_widget(self) -> None:
        splitter = QSplitter(Qt.Orientation.Horizontal, self)

        self.table = FileTable(splitter)

        self.tabs = QTabWidget(splitter)
        self.general_page = self._empty_page()
        self.stars_page = self._empty_page()
        self.tabs.addTab(self.general_page, "General")
        self.tabs.addTab(self.stars_page, "Stars")

        splitter.addWidget(self.table)
        splitter.addWidget(self.tabs)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([600, 400])

        self.setCentralWidget(splitter)

    def _empty_page(self) -> QWidget:
        page = QWidget()
        QVBoxLayout(page).setContentsMargins(8, 8, 8, 8)
        return page

    def open_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(self, "Add files", "")
        if not paths:
            self.statusBar().showMessage("Open cancelled")
            return

        added = self.table.add_files(paths)
        if added:
            self.statusBar().showMessage(f"Added {added} file(s)")
        else:
            self.statusBar().showMessage("Files already in the list")
