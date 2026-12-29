"""Task list view (Tasks View).

The view knows nothing about the backend: it receives data through
set_tasks() from MainWindow and reports selection via task_selected(task_id).
Rows are TaskRow widgets; the list scrolls when there are many tasks.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget

from src.ui.widgets.task_row import TaskRow, attempts_label

__all__ = ["SAMPLE_TASKS", "TasksView", "attempts_label"]

# Sample data for the foundation phase (backend integration: phase 3).
# Tuple format: (id, name, description, attempts_count).
SAMPLE_TASKS = [
    (1, "Two Sum", "Find two numbers that add up to target sum.", 3),
    (2, "Reverse Linked List", "Reverse a singly linked list in place.", 2),
    (3, "Valid Parentheses", "Check if brackets are opened and closed correctly.", 5),
    (4, "Merge Two Sorted Lists", "Merge two sorted lists into one sorted list.", 2),
    (5, "Binary Search", "Find target value in a sorted array.", 4),
]


class TasksView(QWidget):
    """Task list; emits task_selected(id) when a row is clicked or activated."""

    task_selected = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)

        self._rows_layout = QVBoxLayout()
        self._rows_layout.setSpacing(10)
        self._rows_layout.setContentsMargins(24, 20, 24, 20)

        container = QWidget()
        container.setLayout(self._rows_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(container)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll)

        self.set_tasks(SAMPLE_TASKS)

    def set_tasks(self, tasks) -> None:
        """Display tasks: a list of (id, name, description, attempts_count) tuples."""
        # Clear the previous rows.
        while self._rows_layout.count():
            item = self._rows_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not tasks:
            empty = QLabel(
                "No tasks yet.\nImport tasks from a CSV file to get started."
            )
            empty.setObjectName("muted")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._rows_layout.addWidget(empty)
        else:
            for task_id, name, description, attempts_count in tasks:
                row = TaskRow(task_id, name, description, attempts_count)
                row.clicked.connect(self.task_selected.emit)
                self._rows_layout.addWidget(row)

        self._rows_layout.addStretch(1)
