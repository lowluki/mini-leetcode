"""Main application window: header, navigation and backend integration.

MainWindow is the single integration point between the views and the
backend. The views know nothing about the database; they receive data
through their set_* methods and report user actions through signals.
No SQL lives in the UI: this module only calls existing backend
functions and services.
"""

from PySide6.QtCore import QPointF, QSettings, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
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

from src.database.attempts import edit_attempt, get_attempts
from src.database.connection import get_connection
from src.database.tasks import get_tasks
from src.services.csv_importer import import_csv
from src.services.task_service import get_task_details
from src.ui.dialogs.import_dialogs import (
    ImportErrorDialog,
    ImportResultDialog,
    choose_csv_file,
)
from src.ui.theme import DARK, LIGHT, stylesheet
from src.ui.views.attempts_view import AttemptsView
from src.ui.views.tasks_view import TasksView


class MainWindow(QMainWindow):
    """Main window with a header and view switching (QStackedWidget)."""

    import_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini LeetCode")
        self.resize(1000, 700)
        self.settings = QSettings("MiniLeetCode", "MiniLeetCode")
        self.theme_mode = self.settings.value("theme/mode", DARK)
        if self.theme_mode not in (DARK, LIGHT):
            self.theme_mode = DARK
        self.setStyleSheet(stylesheet(self.theme_mode))
        self.initUI()
        self.refresh_tasks()

    def initUI(self):
        # Header: application title, refresh and the CSV import button.
        title = QLabel("</>  Mini LeetCode")
        title.setObjectName("appTitle")

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.refresh_tasks)

        self.theme_button = QPushButton()
        self.theme_button.setToolTip("Switch between light and dark mode")
        self.theme_button.clicked.connect(self.toggle_theme)
        self._update_theme_button()

        import_button = QPushButton("Import CSV")
        import_button.setObjectName("accentButton")
        import_button.clicked.connect(self.import_tasks)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.addWidget(title)
        header_layout.addStretch(1)
        header_layout.addWidget(refresh_button)
        header_layout.addWidget(self.theme_button)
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
        self.attempts_view.difficulty_changed.connect(self._edit_difficulty)
        self.attempts_view.status_changed.connect(self._edit_status)
        self._current_task_id = None

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(header)
        layout.addWidget(self.stack, stretch=1)
        self.setCentralWidget(central)
        self.statusBar().showMessage("Ready")

    # -- Theme ---------------------------------------------------------------

    def toggle_theme(self) -> None:
        """Switch between the light and dark theme and remember the choice."""
        self.theme_mode = LIGHT if self.theme_mode == DARK else DARK
        self.setStyleSheet(stylesheet(self.theme_mode))
        self.settings.setValue("theme/mode", self.theme_mode)
        self._update_theme_button()

    def _update_theme_button(self) -> None:
        """Label the theme button with the mode it switches to.

        The bulb icon glows yellow in light mode and is switched off
        (gray) in dark mode.
        """
        self.theme_button.setText(
            "Light mode" if self.theme_mode == DARK else "Dark mode"
        )
        self.theme_button.setIcon(self._bulb_icon(lit=self.theme_mode == LIGHT))
        self.theme_button.setIconSize(QSize(18, 18))

    @staticmethod
    def _bulb_icon(lit: bool) -> QIcon:
        """Draw a small light bulb: glowing yellow when lit, gray when off."""
        pixmap = QPixmap(36, 36)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QPointF(18, 15)
        if lit:
            # Soft yellow glow behind the bulb.
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(250, 204, 21, 70))
            painter.drawEllipse(center, 15, 15)
            painter.setBrush(QColor("#facc15"))
            painter.setPen(QPen(QColor("#eab308"), 2))
        else:
            painter.setBrush(QColor("#6b7280"))
            painter.setPen(QPen(QColor("#9aa7b4"), 2))
        painter.drawEllipse(center, 8, 8)
        # Bulb base.
        base = QColor("#eab308") if lit else QColor("#9aa7b4")
        painter.setPen(QPen(base, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(14.5, 26), QPointF(21.5, 26))
        painter.drawLine(QPointF(15.5, 30), QPointF(20.5, 30))
        if lit:
            # Short rays around the glowing bulb.
            painter.setPen(QPen(QColor("#facc15"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for x1, y1, x2, y2 in (
                (18, 1.5, 18, 4.5), (6, 5, 8, 7), (30, 5, 28, 7),
                (3.5, 15, 6.5, 15), (32.5, 15, 29.5, 15),
            ):
                painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        painter.end()
        return QIcon(pixmap)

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
        self._current_task_id = task_id
        self.attempts_view.set_task_details(task, attempts)
        self.stack.setCurrentWidget(self.attempts_view)

    def _edit_difficulty(self, attempt_id: int, difficulty) -> None:
        """Save a difficulty change (None or "easy"/"medium"/"hard")."""
        self._edit_attempt(attempt_id, difficulty=difficulty)

    def _edit_status(self, attempt_id: int, is_successful) -> None:
        """Save a status change (None, True or False)."""
        self._edit_attempt(attempt_id, is_successful=is_successful)

    def _edit_attempt(self, attempt_id: int, **changes) -> None:
        """Persist one edited attempt field via the backend edit_attempt().

        Only the changed field is passed, so the backend performs a
        partial update; an explicit None clears the field.
        """
        try:
            with get_connection() as connection:
                updated = edit_attempt(connection, attempt_id, **changes)
                connection.commit()
        except Exception as error:
            self._show_error(
                "Could not save the change",
                f"The attempt could not be updated.\n\n{error}",
            )
            if self._current_task_id is not None:
                self.show_attempts(self._current_task_id)
            return
        if not updated:
            self._show_error(
                "Attempt not found",
                "This attempt no longer exists in the database. "
                "The history will be refreshed.",
            )
            if self._current_task_id is not None:
                self.show_attempts(self._current_task_id)
            return
        self.statusBar().showMessage("Attempt updated")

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
            self._show_import_error("The selected CSV file was not found.")
            return
        except ValueError as error:
            self._show_import_error(str(error))
            return
        except Exception as error:  # database errors and anything unexpected
            self._show_import_error(f"The import failed.\n\n{error}")
            return
        dialog = ImportResultDialog(stats, self)
        dialog.setStyleSheet(stylesheet(self.theme_mode))
        dialog.exec()
        self.refresh_tasks()
        self.show_tasks()

    # -- Helpers -------------------------------------------------------------

    def _show_import_error(self, message: str) -> None:
        dialog = ImportErrorDialog(message, self)
        dialog.setStyleSheet(stylesheet(self.theme_mode))
        dialog.exec()

    def _show_error(self, title: str, message: str) -> None:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Critical)
        box.setWindowTitle(title)
        box.setText(message)
        box.setStyleSheet(stylesheet(self.theme_mode))
        box.exec()
