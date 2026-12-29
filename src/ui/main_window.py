"""Main application window: header, navigation and backend integration.

MainWindow is the single integration point between the views and the
backend. The views know nothing about the database; they receive data
through their set_* methods and report user actions through signals.
No SQL lives in the UI: this module only calls existing backend
functions and services.
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.database.attempts import get_attempts
from src.database.connection import get_connection
from src.database.tasks import get_tasks
from src.services.csv_importer import import_csv
from src.services.task_service import get_task_details
from src.ui.dialogs.import_dialogs import (
    ImportResultDialog,
    choose_csv_file,
    show_import_error,
)
from src.ui.theme import stylesheet
from src.ui.views.attempts_view import AttemptsView
from src.ui.views.tasks_view import TasksView


class MainWindow(QMainWindow):
    """Main window with a header and view switching (QStackedWidget)."""

    import_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini LeetCode")
        self.resize(1000, 700)
        self.setStyleSheet(stylesheet())
        self.initUI()
        self.refresh_tasks()

    def initUI(self):
        # Header: application title, refresh and the CSV import button.
        title = QLabel("</>  Mini LeetCode")
        title.setObjectName("appTitle")

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.refresh_tasks)

        import_button = QPushButton("Import CSV")
        import_button.setObjectName("accentButton")
        import_button.clicked.connect(self.import_tasks)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.addWidget(title)
        header_layout.addStretch(1)
        header_layout.addWidget(refresh_button)
        header_layout.addWidget(import_button)

        header = QFrame()
        header.setObjectName("header")
        header.setLayout(header_layout)

        # Views and navigation between them.
        self.tasks_view = TasksView()
        self.attempts_view = AttemptsView()

        self.stack = QStackedWidget()
        self.stack.addWidget(self.tasks_view)      # index 0: task list
        self.stack.addWidget(self.attempts_view)   # index 1: attempt history

        self.tasks_view.task_selected.connect(self.show_attempts)
        self.attempts_view.back_requested.connect(self.show_tasks)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(header)
        layout.addWidget(self.stack, stretch=1)
        self.setCentralWidget(central)
        self.statusBar().showMessage("Ready")

    # -- Backend integration -------------------------------------------------

    def refresh_tasks(self) -> None:
        """Load tasks from the database and show them in the task list.

        The attempt count for each task is computed here with the
        existing get_attempts() backend function, because get_tasks()
        does not return it yet.
        """
        try:
            with get_connection() as connection:
                tasks = [
                    (task_id, name, description,
                     len(get_attempts(connection, task_id)))
                    for task_id, name, description in get_tasks(connection)
                ]
        except Exception as error:  # database unreachable, bad .env, ...
            self.tasks_view.set_tasks([])
            self.statusBar().showMessage("Could not load tasks from the database")
            self._show_error(
                "Could not load tasks",
                "The application could not read tasks from the database.\n\n"
                f"{error}\n\n"
                "Check that PostgreSQL is running and the .env file is "
                "configured, then press Refresh.",
            )
            return
        self.tasks_view.set_tasks(tasks)
        self.statusBar().showMessage(f"{len(tasks)} task(s) loaded")

    def show_attempts(self, task_id: int) -> None:
        """Show the attempt history for the given task id."""
        try:
            with get_connection() as connection:
                details = get_task_details(connection, task_id)
        except Exception as error:
            self._show_error(
                "Could not load attempts",
                f"The attempt history could not be loaded.\n\n{error}",
            )
            return
        if details is None:
            self._show_error(
                "Task not found",
                "This task no longer exists in the database. "
                "The list will be refreshed.",
            )
            self.refresh_tasks()
            self.show_tasks()
            return
        task, attempts = details
        self.attempts_view.set_task_details(task, attempts)
        self.stack.setCurrentWidget(self.attempts_view)

    def show_tasks(self) -> None:
        """Return to the task list."""
        self.stack.setCurrentWidget(self.tasks_view)

    def import_tasks(self) -> None:
        """Import tasks from a CSV file chosen by the user."""
        self.import_requested.emit()
        path = choose_csv_file(self)
        if path is None:
            return
        try:
            stats = import_csv(path)
        except FileNotFoundError:
            show_import_error(self, "The selected CSV file was not found.")
            return
        except ValueError as error:
            show_import_error(self, str(error))
            return
        except Exception as error:  # database errors and anything unexpected
            show_import_error(
                self,
                f"The import failed.\n\n{error}",
            )
            return
        ImportResultDialog(stats, self).exec()
        self.refresh_tasks()
        self.show_tasks()

    # -- Helpers -------------------------------------------------------------

    def _show_error(self, title: str, message: str) -> None:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Critical)
        box.setWindowTitle(title)
        box.setText(message)
        box.setStyleSheet(stylesheet())
        box.exec()
