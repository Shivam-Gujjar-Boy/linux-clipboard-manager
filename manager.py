"""PyQt6 manager window for viewing and searching all clipboard items."""

import sys
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QListWidget, QListWidgetItem, QLabel,
    QTextEdit, QSplitter, QFrame, QMessageBox, QAbstractItemView
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QKeySequence, QShortcut

from database import (
    init_db, get_all_clips, search_clips, delete_clip,
    clear_all_clips, get_clip_by_id
)
from clipboard_utils import set_clipboard


class ClipManager(QMainWindow):
    """Main window for managing saved clipboard items."""

    def __init__(self):
        super().__init__()
        self.current_clip_id = None
        self.setup_ui()
        self.refresh_list()

    def setup_ui(self) -> None:
        """Set up the manager window UI."""
        self.setWindowTitle("Clipboard Manager")
        self.setMinimumSize(800, 600)

        # Dark theme styling
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
        """)

        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #1e1e1e;")
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header bar
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-bottom: 1px solid #444444;
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 10, 20, 10)

        title = QLabel("📋 Clipboard Manager")
        title.setStyleSheet("color: #ffffff; font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Search box
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search clips... (Ctrl+F)")
        self.search_input.setFixedWidth(300)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #444444;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #5a9eff;
            }
        """)
        self.search_input.textChanged.connect(self.on_search)
        header_layout.addWidget(self.search_input)

        # Search shortcut
        search_shortcut = QShortcut(QKeySequence("Ctrl+F"), self)
        search_shortcut.activated.connect(self.focus_search)

        main_layout.addWidget(header)

        # Content area with splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet("background-color: #1e1e1e;")

        # Left panel - clip list
        list_frame = QFrame()
        list_frame.setStyleSheet("background-color: #1e1e1e;")
        list_layout = QVBoxLayout(list_frame)
        list_layout.setContentsMargins(0, 0, 0, 0)

        self.clip_list = QListWidget()
        self.clip_list.setStyleSheet("""
            QListWidget {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: none;
                border-right: 1px solid #444444;
                font-size: 13px;
            }
            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #2b2b2b;
            }
            QListWidget::item:selected {
                background-color: #3a3a3a;
            }
            QListWidget::item:hover {
                background-color: #2b2b2b;
            }
        """)
        self.clip_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.clip_list.itemClicked.connect(self.on_clip_selected)
        self.clip_list.itemDoubleClicked.connect(self.on_clip_double_clicked)
        list_layout.addWidget(self.clip_list)

        splitter.addWidget(list_frame)

        # Right panel - clip preview
        preview_frame = QFrame()
        preview_frame.setStyleSheet("background-color: #2b2b2b;")
        preview_layout = QVBoxLayout(preview_frame)
        preview_layout.setContentsMargins(20, 20, 20, 20)

        # Note display
        self.note_label = QLabel("Note:")
        self.note_label.setStyleSheet("color: #aaaaaa; font-size: 12px; font-weight: bold;")
        preview_layout.addWidget(self.note_label)

        self.note_display = QTextEdit()
        self.note_display.setReadOnly(True)
        self.note_display.setMaximumHeight(80)
        self.note_display.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #444444;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
        """)
        preview_layout.addWidget(self.note_display)

        # Content display
        content_label = QLabel("Content:")
        content_label.setStyleSheet("color: #aaaaaa; font-size: 12px; font-weight: bold;")
        preview_layout.addWidget(content_label)

        self.content_display = QTextEdit()
        self.content_display.setReadOnly(True)
        self.content_display.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #444444;
                border-radius: 6px;
                padding: 12px;
                font-family: 'Monospace', monospace;
                font-size: 13px;
            }
        """)
        preview_layout.addWidget(self.content_display)

        # Timestamp
        self.timestamp_label = QLabel()
        self.timestamp_label.setStyleSheet("color: #666666; font-size: 11px;")
        preview_layout.addWidget(self.timestamp_label)

        preview_layout.addStretch()

        # Action buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.copy_btn = QPushButton("Copy to Clipboard")
        self.copy_btn.setFixedHeight(36)
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a9eff;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #4a8eef;
            }
            QPushButton:pressed {
                background-color: #3a7edf;
            }
            QPushButton:disabled {
                background-color: #444444;
                color: #888888;
            }
        """)
        self.copy_btn.clicked.connect(self.copy_selected)
        btn_layout.addWidget(self.copy_btn)

        delete_btn = QPushButton("Delete")
        delete_btn.setFixedHeight(36)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        delete_btn.clicked.connect(self.delete_selected)
        btn_layout.addWidget(delete_btn)

        preview_layout.addLayout(btn_layout)

        splitter.addWidget(preview_frame)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)

        main_layout.addWidget(splitter)

        # Status bar
        self.status_bar = QLabel("Ready")
        self.status_bar.setStyleSheet("""
            QLabel {
                background-color: #2b2b2b;
                color: #888888;
                padding: 5px 20px;
                font-size: 11px;
            }
        """)
        self.statusBar().addWidget(self.status_bar)

    def refresh_list(self, clips: list | None = None) -> None:
        """Refresh the clip list."""
        self.clip_list.clear()

        if clips is None:
            clips = get_all_clips()

        for clip_id, content, note, timestamp in clips:
            # Format display text
            display_text = note if note else "(No note)"
            preview = content[:50].replace('\n', ' ')
            if len(content) > 50:
                preview += "..."

            item = QListWidgetItem(f"{display_text}")
            item.setData(Qt.ItemDataRole.UserRole, clip_id)
            item.setData(Qt.ItemDataRole.UserRole + 1, preview)

            # Color code items with notes vs without
            if note:
                item.setForeground(Qt.GlobalColor.white)
            else:
                item.setForeground(Qt.GlobalColor.lightGray)

            self.clip_list.addItem(item)

        self.status_bar.setText(f"Showing {len(clips)} clip(s)")

    def on_search(self, query: str) -> None:
        """Handle search input change."""
        if query.strip():
            clips = search_clips(query.strip())
            self.refresh_list(clips)
            self.status_bar.setText(f"Found {len(clips)} match(es) for '{query}'")
        else:
            self.refresh_list()

    def focus_search(self) -> None:
        """Focus the search input."""
        self.search_input.setFocus()
        self.search_input.selectAll()

    def on_clip_selected(self, item: QListWidgetItem) -> None:
        """Handle clip selection."""
        clip_id = item.data(Qt.ItemDataRole.UserRole)
        self.current_clip_id = clip_id
        self.update_preview(clip_id)

    def on_clip_double_clicked(self, item: QListWidgetItem) -> None:
        """Handle clip double-click - copy to clipboard."""
        clip_id = item.data(Qt.ItemDataRole.UserRole)
        self.copy_to_clipboard(clip_id)

    def update_preview(self, clip_id: int) -> None:
        """Update the preview panel with clip details."""
        clip = get_clip_by_id(clip_id)
        if clip:
            _, content, note, timestamp = clip

            self.note_display.setPlainText(note if note else "No note added")
            self.content_display.setPlainText(content)

            try:
                dt = datetime.fromisoformat(timestamp)
                formatted = dt.strftime("%B %d, %Y at %I:%M %p")
            except Exception:
                formatted = timestamp

            self.timestamp_label.setText(f"Saved: {formatted}")
            self.copy_btn.setEnabled(True)
        else:
            self.copy_btn.setEnabled(False)

    def copy_selected(self) -> None:
        """Copy the selected clip to clipboard."""
        if self.current_clip_id:
            self.copy_to_clipboard(self.current_clip_id)

    def copy_to_clipboard(self, clip_id: int) -> None:
        """Copy a clip's content to the system clipboard."""
        clip = get_clip_by_id(clip_id)
        if clip:
            _, content, _, _ = clip
            set_clipboard(content)
            self.status_bar.setText("Copied to clipboard!")

            # Flash effect
            self.status_bar.setStyleSheet("""
                QLabel {
                    background-color: #27ae60;
                    color: #ffffff;
                    padding: 5px 20px;
                    font-size: 11px;
                }
            """)
            QTimer.singleShot(1000, self.reset_status_style)

    def reset_status_style(self) -> None:
        """Reset status bar style."""
        self.status_bar.setStyleSheet("""
            QLabel {
                background-color: #2b2b2b;
                color: #888888;
                padding: 5px 20px;
                font-size: 11px;
            }
        """)
        self.status_bar.setText("Ready")

    def delete_selected(self) -> None:
        """Delete the selected clip."""
        if not self.current_clip_id:
            return

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle("Delete Clip")
        msg.setText("Are you sure you want to delete this clip?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
                color: #e0e0e0;
            }
            QPushButton {
                background-color: #444444;
                color: #e0e0e0;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px 16px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
            QPushButton#qt_msgbox_button_no {
                background-color: #444444;
            }
        """)

        if msg.exec() == QMessageBox.StandardButton.Yes:
            delete_clip(self.current_clip_id)
            self.current_clip_id = None
            self.note_display.clear()
            self.content_display.clear()
            self.timestamp_label.clear()
            self.copy_btn.setEnabled(False)
            self.refresh_list()
            self.status_bar.setText("Clip deleted")

    def closeEvent(self, event) -> None:
        """Handle window close."""
        event.accept()


def show_manager() -> None:
    """Show the clipboard manager window."""
    app = QApplication.instance()
    is_new = app is None

    if is_new:
        app = QApplication(sys.argv)

    # Initialize database
    init_db()

    manager = ClipManager()
    manager.show()

    if is_new:
        sys.exit(app.exec())


if __name__ == "__main__":
    show_manager()
