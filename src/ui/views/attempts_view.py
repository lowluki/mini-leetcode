"""Attempt history view for the selected task (Attempts View).

The view knows nothing about the backend: it receives data through
set_task_details() from MainWindow and reports going back via back_requested().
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
    """Task details and its attempt list; emits back_requested()."""

    back_requested = Signal()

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

        total = len(attempts)
        successful = sum(1 for attempt in attempts if attempt[3] is True)
        noun = "attempt" if total == 1 else "attempts"
        self._summary_label.setText(f"{total} {noun} · {successful} successful")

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

        for number, (_id, _task_id, difficulty, is_successful, created_at) in enumerate(
            attempts, start=1
        ):
            row = AttemptRow(number, difficulty, is_successful, created_at)
            self._attempts_layout.addWidget(row)
