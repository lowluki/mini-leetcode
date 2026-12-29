"""Task list view (Tasks View).

The view knows nothing about the backend: it receives data through
set_tasks() from MainWindow and reports selection via task_selected(task_id).
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

# Sample data for the foundation phase (backend integration: phase 3).
# Tuple format: (id, name, description, attempts_count).
SAMPLE_TASKS = [
    (1, "Two Sum", "Find two numbers that add up to target sum.", 3),
    (2, "Reverse Linked List", "Reverse a singly linked list in place.", 2),
    (3, "Valid Parentheses", "Check if brackets are opened and closed correctly.", 5),
    (4, "Merge Two Sorted Lists", "Merge two sorted lists into one sorted list.", 2),
    (5, "Binary Search", "Find target value in a sorted array.", 4),
]


def attempts_label(count: int) -> str:
    """Return the attempts badge label with correct pluralization."""
    word = "attempt" if count == 1 else "attempts"
    return f"↻ {count} {word}"


class TaskRow(QFrame):
    """A single task row: name and description on the left, attempt count on the right."""

    clicked = Signal(int)

    def __init__(self, task_id: int, name: str, description: str, attempts_count: int):
        super().__init__()
        self._task_id = task_id
        self.setObjectName("taskRow")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        name_label = QLabel(name)
        name_label.setObjectName("taskName")

        description_label = QLabel(description or "")
        description_label.setObjectName("taskDescription")
        description_label.setWordWrap(True)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        text_layout.addWidget(name_label)
        text_layout.addWidget(description_label)

        badge = QLabel(attempts_label(attempts_count))
        badge.setObjectName("attemptsBadge")
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.addLayout(text_layout, stretch=1)
        layout.addWidget(badge, alignment=Qt.AlignmentFlag.AlignVCenter)

    def mousePressEvent(self, event):
        """Clicking anywhere on the row selects the task."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._task_id)
        super().mousePressEvent(event)


class TasksView(QWidget):
    """Task list; emits task_selected(id) when a row is clicked."""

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
