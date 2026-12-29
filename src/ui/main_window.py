"""Główne okno aplikacji: nagłówek i nawigacja między widokami.

MainWindow jest jedynym miejscem integracji widoków. W fazie fundamentu
pracuje na danych testowych; podpięcie backendu nastąpi w fazie 3.
"""

from datetime import datetime

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.ui.theme import stylesheet
from src.ui.views.attempts_view import AttemptsView
from src.ui.views.tasks_view import SAMPLE_TASKS, TasksView

# Przykładowa historia prób dla danych testowych (faza 1).
# Format krotki: (id, task_id, difficulty, is_successful, created_at).
SAMPLE_ATTEMPTS = {
    1: [
        (1, 1, None, None, datetime(2026, 12, 10, 18, 30)),
        (2, 1, "easy", False, datetime(2026, 12, 12, 20, 15)),
        (3, 1, "easy", True, datetime(2026, 12, 14, 19, 45)),
    ],
    2: [
        (4, 2, None, None, datetime(2026, 12, 11, 17, 0)),
        (5, 2, "medium", True, datetime(2026, 12, 15, 21, 10)),
    ],
    3: [
        (6, 3, None, None, datetime(2026, 12, 9, 16, 20)),
        (7, 3, "easy", False, datetime(2026, 12, 10, 19, 5)),
        (8, 3, "easy", False, datetime(2026, 12, 11, 19, 40)),
        (9, 3, "medium", True, datetime(2026, 12, 13, 18, 55)),
        (10, 3, "medium", True, datetime(2026, 12, 16, 20, 30)),
    ],
    4: [
        (11, 4, None, None, datetime(2026, 12, 12, 15, 45)),
        (12, 4, "easy", True, datetime(2026, 12, 17, 19, 25)),
    ],
    5: [
        (13, 5, None, None, datetime(2026, 12, 8, 18, 10)),
        (14, 5, "easy", False, datetime(2026, 12, 9, 20, 0)),
        (15, 5, "easy", True, datetime(2026, 12, 12, 17, 35)),
        (16, 5, "hard", True, datetime(2026, 12, 18, 21, 15)),
    ],
}


class MainWindow(QMainWindow):
    """Okno główne z nagłówkiem i przełączaniem widoków (QStackedWidget)."""

    import_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini LeetCode")
        self.resize(1000, 700)
        self.setStyleSheet(stylesheet())
        self.initUI()

    def initUI(self):
        # Nagłówek: tytuł aplikacji i przycisk importu CSV.
        title = QLabel("</>  Mini LeetCode")
        title.setObjectName("appTitle")

        import_button = QPushButton("Import CSV")
        import_button.setObjectName("accentButton")
        # Import z GUI powstanie w fazie 2 (agent C); na razie tylko sygnał.
        import_button.clicked.connect(self.import_requested.emit)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.addWidget(title)
        header_layout.addStretch(1)
        header_layout.addWidget(import_button)

        header = QFrame()
        header.setObjectName("header")
        header.setLayout(header_layout)

        # Widoki i nawigacja między nimi.
        self.tasks_view = TasksView()
        self.attempts_view = AttemptsView()

        self.stack = QStackedWidget()
        self.stack.addWidget(self.tasks_view)      # indeks 0: lista zadań
        self.stack.addWidget(self.attempts_view)   # indeks 1: historia prób

        self.tasks_view.task_selected.connect(self.show_attempts)
        self.attempts_view.back_requested.connect(self.show_tasks)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(header)
        layout.addWidget(self.stack, stretch=1)
        self.setCentralWidget(central)

    def show_attempts(self, task_id: int) -> None:
        """Pokazuje historię prób zadania o danym id (dane testowe)."""
        task = next(
            ((tid, name, desc) for tid, name, desc, _count in SAMPLE_TASKS
             if tid == task_id),
            None,
        )
        if task is None:
            return
        self.attempts_view.set_task_details(task, SAMPLE_ATTEMPTS.get(task_id, []))
        self.stack.setCurrentWidget(self.attempts_view)

    def show_tasks(self) -> None:
        """Wraca do listy zadań."""
        self.stack.setCurrentWidget(self.tasks_view)
