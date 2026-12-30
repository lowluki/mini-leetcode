"""Attempt history view for the selected task (Attempts View).

The view knows nothing about the backend: it receives data through
set_task_details() from MainWindow and reports user actions via signals:
back_requested(), difficulty_changed(attempt_id, difficulty) and
status_changed(attempt_id, is_successful). Difficulty is None or one of
the exact lowercase enum values "easy", "medium", "hard"; is_successful
is None, True or False. Only the changed field is reported, so the
coordinator can persist exactly that field.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.ui.widgets.attempt_row import AttemptRow


class AttemptsView(QWidget):
    """Task details and its attempt list; emits back and edit signals."""

    back_requested = Signal()
    difficulty_changed = Signal(int, object)
    status_changed = Signal(int, object)

    def __init__(self, parent=None):
        super().__init__(parent)

        back_button = QPushButton("← Tasks")
        back_button.setObjectName("backButton")
        back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        back_button.clicked.connect(self.back_requested.emit)

        self._title_label = QLabel()
        self._title_label.setObjectName("viewTitle")
        self._title_label.setWordWrap(True)

        self._description_label = QLabel()
        self._description_label.setObjectName("taskDescription")
        self._description_label.setWordWrap(True)

        self._summary_label = QLabel()
        self._summary_label.setObjectName("muted")

        self._attempts = []

        self._attempts_layout = QVBoxLayout()
        self._attempts_layout.setSpacing(10)
        self._attempts_layout.setContentsMargins(0, 8, 0, 0)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 16, 24, 20)
        content_layout.addWidget(back_button, alignment=Qt.AlignmentFlag.AlignLeft)
        content_layout.addWidget(self._title_label)
        content_layout.addWidget(self._description_label)
        content_layout.addWidget(self._summary_label)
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
        """Display a task and its attempts.

        task: (id, name, description) tuple
        attempts: list of (id, task_id, difficulty, is_successful, created_at) tuples
        """
        _task_id, name, description = task
        self._title_label.setText(name)
        self._description_label.setText(description or "")

        # Keep a mutable copy so the summary can follow status edits
        # without reloading from the database.
        self._attempts = [list(attempt) for attempt in attempts]
        self._refresh_summary()

        while self._attempts_layout.count():
            item = self._attempts_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not attempts:
            empty = QLabel("No attempts for this task yet.")
            empty.setObjectName("muted")
            self._attempts_layout.addWidget(empty)
            return

        for number, (
            attempt_id,
            _task_id,
            difficulty,
            is_successful,
            created_at,
        ) in enumerate(attempts, start=1):
            row = AttemptRow(
                attempt_id, number, difficulty, is_successful, created_at
            )
            row.difficulty_changed.connect(self._on_difficulty_changed)
            row.status_changed.connect(self._on_status_changed)
            self._attempts_layout.addWidget(row)

    def _refresh_summary(self) -> None:
        total = len(self._attempts)
        successful = sum(1 for attempt in self._attempts if attempt[3] is True)
        noun = "attempt" if total == 1 else "attempts"
        self._summary_label.setText(f"{total} {noun} · {successful} successful")

    def _on_difficulty_changed(self, attempt_id: int, difficulty) -> None:
        for attempt in self._attempts:
            if attempt[0] == attempt_id:
                attempt[2] = difficulty
                break
        self.difficulty_changed.emit(attempt_id, difficulty)

    def _on_status_changed(self, attempt_id: int, is_successful) -> None:
        for attempt in self._attempts:
            if attempt[0] == attempt_id:
                attempt[3] = is_successful
                break
        self._refresh_summary()
        self.status_changed.emit(attempt_id, is_successful)
