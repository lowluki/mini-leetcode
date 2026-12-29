"""Widok historii prób wybranego zadania (Attempts View).

Widok nie zna backendu: dane dostaje metodą set_task_details() od
MainWindow, a powrót do listy zgłasza sygnałem back_requested().
"""

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.ui.theme import FAILURE, SUCCESS, TEXT_SECONDARY


def _format_date(value) -> str:
    """Formatuje datę próby; przyjmuje datetime albo gotowy string."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M")
    return str(value) if value else "—"


class AttemptRow(QFrame):
    """Pojedynczy wiersz próby: data, trudność i status."""

    def __init__(self, difficulty, is_successful, created_at):
        super().__init__()
        self.setObjectName("attemptRow")

        date_label = QLabel(_format_date(created_at))

        difficulty_label = QLabel(difficulty if difficulty else "—")
        difficulty_label.setObjectName("muted")

        if is_successful is True:
            status_text, status_color = "✓ Sukces", SUCCESS
        elif is_successful is False:
            status_text, status_color = "✗ Porażka", FAILURE
        else:
            status_text, status_color = "— Brak statusu", TEXT_SECONDARY
        status_label = QLabel(status_text)
        status_label.setStyleSheet(f"color: {status_color};")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.addWidget(date_label, stretch=1)
        layout.addWidget(difficulty_label, stretch=1)
        layout.addWidget(status_label)


class AttemptsView(QWidget):
    """Szczegóły zadania i lista jego prób; emituje back_requested()."""

    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        back_button = QPushButton("← Zadania")
        back_button.setObjectName("backButton")
        back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        back_button.clicked.connect(self.back_requested.emit)

        self._title_label = QLabel()
        self._title_label.setObjectName("viewTitle")

        self._description_label = QLabel()
        self._description_label.setObjectName("taskDescription")
        self._description_label.setWordWrap(True)

        self._attempts_layout = QVBoxLayout()
        self._attempts_layout.setSpacing(10)
        self._attempts_layout.setContentsMargins(0, 8, 0, 0)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 16, 24, 20)
        content_layout.addWidget(back_button, alignment=Qt.AlignmentFlag.AlignLeft)
        content_layout.addWidget(self._title_label)
        content_layout.addWidget(self._description_label)
        content_layout.addLayout(self._attempts_layout)
        content_layout.addStretch(1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll)

    def set_task_details(self, task, attempts) -> None:
        """Wyświetla zadanie i próby.

        task: krotka (id, name, description)
        attempts: lista krotek (id, task_id, difficulty, is_successful, created_at)
        """
        _task_id, name, description = task
        self._title_label.setText(name)
        self._description_label.setText(description or "")

        while self._attempts_layout.count():
            item = self._attempts_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not attempts:
            empty = QLabel("Brak prób dla tego zadania.")
            empty.setObjectName("muted")
            self._attempts_layout.addWidget(empty)
            return

        for _id, _task_id, difficulty, is_successful, created_at in attempts:
            row = AttemptRow(difficulty, is_successful, created_at)
            self._attempts_layout.addWidget(row)
