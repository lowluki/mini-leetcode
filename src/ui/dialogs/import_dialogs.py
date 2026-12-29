"""Dialogs for importing tasks from a CSV file.

This module only handles the user interface side of the import: picking a
file, showing the import summary and reporting a fatal import error. It does
not call the backend; the coordinator wires these dialogs to the importer
during the integration phase.

Expected import statistics dictionary (produced by the backend importer)::

    {
        "errors": [{"line": int, "error": str}, ...],
        "counter_new_task": int,
        "counter_already_exists": int,
    }

Duplicate tasks automatically get a new attempt during import, so the
summary reports them as existing tasks with a new attempt instead of asking
the user what to do.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.ui.theme import (
    ACCENT,
    BACKGROUND,
    BORDER,
    FAILURE,
    PANEL,
    SUCCESS,
    TEXT,
    TEXT_SECONDARY,
    stylesheet,
)


def choose_csv_file(parent: QWidget | None = None) -> str | None:
    """Ask the user to pick a CSV file.

    Return the selected file path, or ``None`` when the user cancels.
    """
    file_path, _selected_filter = QFileDialog.getOpenFileName(
        parent,
        "Import tasks from CSV",
        "",
        "CSV files (*.csv)",
    )
    return file_path or None


def _count(stats: dict, key: str) -> int:
    """Read an integer counter from the statistics, defaulting to zero."""
    try:
        return int(stats.get(key, 0) or 0)
    except (TypeError, ValueError):
        return 0


def _errors(stats: dict) -> list:
    """Return the list of import errors, tolerating a missing key."""
    errors = stats.get("errors") or []
    return list(errors)


def format_import_summary(stats: dict) -> str:
    """Format the import statistics as a plain-text summary.

    Kept free of any GUI code so it can be unit tested without Qt widgets.
    """
    new_tasks = _count(stats, "counter_new_task")
    existing_tasks = _count(stats, "counter_already_exists")
    errors = _errors(stats)

    lines = [
        f"New tasks imported: {new_tasks}",
        f"Existing tasks with a new attempt: {existing_tasks}",
        f"Rows with errors: {len(errors)}",
    ]
    return "\n".join(lines)


def _dialog_stylesheet() -> str:
    """Return the application stylesheet plus dialog-specific rules."""
    return stylesheet() + f"""
    QDialog {{
        background-color: {BACKGROUND};
        color: {TEXT};
    }}
    QLabel#dialogTitle {{
        font-size: 18px;
        font-weight: bold;
    }}
    QLabel#summaryLabel {{
        background-color: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 12px 16px;
    }}
    QLabel#errorMessage {{
        color: {FAILURE};
    }}
    QListWidget#errorList {{
        background-color: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 8px;
        color: {TEXT_SECONDARY};
    }}
    QListWidget#errorList::item {{
        padding: 4px 6px;
    }}
    QPushButton#okButton {{
        background-color: transparent;
        color: {ACCENT};
        border: 1px solid {ACCENT};
        border-radius: 8px;
        padding: 8px 24px;
        font-weight: bold;
    }}
    QPushButton#okButton:hover {{
        background-color: {PANEL};
    }}
    """


class ImportResultDialog(QDialog):
    """Show the outcome of a CSV import.

    Displays how many tasks were imported as new, how many already existed
    (and received a new attempt) and how many rows failed, followed by a
    scrollable list of per-line errors when there are any.
    """

    def __init__(self, stats: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Import complete")
        self.setModal(True)
        self.setMinimumWidth(480)
        self.setStyleSheet(_dialog_stylesheet())

        errors = _errors(stats)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Import complete")
        title.setObjectName("dialogTitle")
        layout.addWidget(title)

        summary = QLabel(format_import_summary(stats))
        summary.setObjectName("summaryLabel")
        summary.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(summary)

        if errors:
            errors_title = QLabel("Errors")
            errors_title.setStyleSheet(
                f"color: {FAILURE}; font-weight: bold;"
            )
            layout.addWidget(errors_title)

            error_list = QListWidget()
            error_list.setObjectName("errorList")
            for error in errors:
                line = error.get("line", "?")
                message = error.get("error", "Unknown error")
                error_list.addItem(f"Line {line}: {message}")
            # Keep the dialog compact; the list scrolls when needed.
            error_list.setMaximumHeight(180)
            layout.addWidget(error_list)
        else:
            success = QLabel("No errors — every row was imported.")
            success.setStyleSheet(f"color: {SUCCESS};")
            layout.addWidget(success)

        layout.addLayout(self._button_row())

    def _button_row(self) -> QHBoxLayout:
        """Build the bottom row with a single OK button."""
        row = QHBoxLayout()
        row.addStretch()
        ok_button = QPushButton("OK")
        ok_button.setObjectName("okButton")
        ok_button.setDefault(True)
        ok_button.clicked.connect(self.accept)
        row.addWidget(ok_button)
        return row


class ImportErrorDialog(QDialog):
    """Show a fatal import error that prevented the import from running."""

    def __init__(self, message: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Import failed")
        self.setModal(True)
        self.setMinimumWidth(420)
        self.setStyleSheet(_dialog_stylesheet())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Import failed")
        title.setObjectName("dialogTitle")
        layout.addWidget(title)

        message_label = QLabel(message)
        message_label.setObjectName("errorMessage")
        message_label.setWordWrap(True)
        message_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(message_label)

        row = QHBoxLayout()
        row.addStretch()
        ok_button = QPushButton("OK")
        ok_button.setObjectName("okButton")
        ok_button.setDefault(True)
        ok_button.clicked.connect(self.accept)
        row.addWidget(ok_button)
        layout.addLayout(row)


def show_import_error(parent: QWidget | None, message: str) -> None:
    """Show a modal dialog reporting a fatal import error."""
    dialog = ImportErrorDialog(message, parent)
    dialog.exec()
