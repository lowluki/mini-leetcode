"""Widok listy zadań (Tasks View).

Widok nie zna backendu: dane dostaje metodą set_tasks() od MainWindow,
a wybór zadania zgłasza sygnałem task_selected(task_id).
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

# Dane testowe na czas fazy fundamentu (integracja z backendem: faza 3).
# Format krotki: (id, name, description, attempts_count).
SAMPLE_TASKS = [
    (1, "Two Sum", "Find two numbers that add up to target sum.", 3),
    (2, "Reverse Linked List", "Reverse a singly linked list in place.", 2),
    (3, "Valid Parentheses", "Check if brackets are opened and closed correctly.", 5),
    (4, "Merge Two Sorted Lists", "Merge two sorted lists into one sorted list.", 2),
    (5, "Binary Search", "Find target value in a sorted array.", 4),
]


def attempts_label(count: int) -> str:
    """Zwraca plakietkę z poprawną polską odmianą słowa „próba”."""
    if count == 1:
        word = "próba"
    elif count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        word = "próby"
    else:
        word = "prób"
    return f"↻ {count} {word}"


class TaskRow(QFrame):
    """Pojedynczy wiersz zadania: nazwa i opis po lewej, licznik prób po prawej."""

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
        """Kliknięcie w dowolne miejsce wiersza wybiera zadanie."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._task_id)
        super().mousePressEvent(event)


class TasksView(QWidget):
    """Lista zadań; emituje task_selected(id) po kliknięciu wiersza."""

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
        """Wyświetla zadania: lista krotek (id, name, description, attempts_count)."""
        # Czyścimy poprzednie wiersze.
        while self._rows_layout.count():
            item = self._rows_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not tasks:
            empty = QLabel(
                "Brak zadań.\nZaimportuj zadania z pliku CSV, aby zacząć."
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
