"""Single attempt row widget for the attempt history view."""

from datetime import datetime

from PySide6.QtCore import QPoint, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QWidgetAction,
)

# Editor options as (label, value, severity). The severity names map to
# colors in the theme stylesheet (see QPushButton#difficultyButton and
# QPushButton#menuOption rules in theme.py), so both themes restyle the
# editors and their menus automatically. Difficulty values are the
# exact lowercase enum values used by the backend.
_DIFFICULTY_OPTIONS = (
    ("—", None, "none"),
    ("easy", "easy", "easy"),
    ("medium", "medium", "medium"),
    ("hard", "hard", "hard"),
)
_STATUS_OPTIONS = (
    ("No status", None, "none"),
    ("Success", True, "success"),
    ("Failed", False, "failed"),
)


def _format_date(value) -> str:
    """Format an attempt date; accepts a datetime or a ready string."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M")
    return str(value) if value else "—"


def _option_for(options, value):
    """Return the (label, value, severity) option matching ``value``."""
    for option in options:
        if option[1] == value and type(option[1]) is type(value):
            return option
    return options[0]


class AttemptRow(QFrame):
    """A single attempt row: number, date, difficulty and status editors.

    Difficulty and status are buttons opening a QMenu of choices. A
    menu is used instead of a QComboBox because its popup closes
    natively and reliably after a choice on every platform (the combo
    popup could stay stuck open under WSLg), and because menu options
    can be colored individually. A user change emits
    difficulty_changed(attempt_id, difficulty) with difficulty in
    {None, "easy", "medium", "hard"} (exact lowercase enum values) or
    status_changed(attempt_id, is_successful) with is_successful in
    {None, True, False}. Setting the initial values in the constructor
    never emits a signal.
    """

    difficulty_changed = Signal(int, object)
    status_changed = Signal(int, object)

    def __init__(
        self, attempt_id, number, difficulty, is_successful, created_at, parent=None
    ):
        super().__init__(parent)
        self.setObjectName("attemptRow")
        self.attempt_id = attempt_id
        self._difficulty = _option_for(_DIFFICULTY_OPTIONS, difficulty)[1]
        self._status = _option_for(_STATUS_OPTIONS, is_successful)[1]
        self._open_menu = None

        number_label = QLabel(f"#{number}")
        number_label.setObjectName("attemptNumber")

        date_label = QLabel(_format_date(created_at))

        self._difficulty_button = self._make_editor_button(
            "difficultyButton", "Difficulty", 120
        )
        self._difficulty_button.clicked.connect(self._open_difficulty_menu)

        self._status_button = self._make_editor_button(
            "statusButton", "Status", 140
        )
        self._status_button.clicked.connect(self._open_status_menu)

        self._refresh_editors()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setSpacing(16)
        layout.addWidget(number_label)
        layout.addWidget(date_label, stretch=1)
        layout.addWidget(self._difficulty_button)
        layout.addWidget(self._status_button)

    @staticmethod
    def _make_editor_button(object_name: str, tooltip: str, width: int):
        button = QPushButton()
        button.setObjectName(object_name)
        button.setToolTip(tooltip)
        button.setFixedWidth(width)
        return button

    def _refresh_editors(self) -> None:
        """Show the current values on the editor buttons, with severity."""
        self._refresh_button(
            self._difficulty_button,
            _option_for(_DIFFICULTY_OPTIONS, self._difficulty),
        )
        self._refresh_button(
            self._status_button, _option_for(_STATUS_OPTIONS, self._status)
        )

    @staticmethod
    def _refresh_button(button: QPushButton, option) -> None:
        label, _value, severity = option
        button.setText(f"{label}  ▾")
        button.setProperty("severity", severity)
        # Dynamic property changes need a style repolish to take effect.
        button.style().unpolish(button)
        button.style().polish(button)
        button.update()

    def _open_difficulty_menu(self) -> None:
        self._show_menu(
            self._difficulty_button, _DIFFICULTY_OPTIONS, self._choose_difficulty
        )

    def _open_status_menu(self) -> None:
        self._show_menu(self._status_button, _STATUS_OPTIONS, self._choose_status)

    def _show_menu(self, button: QPushButton, options, choose) -> None:
        """Open a menu of colored options below the editor button.

        Each option is a flat button inside a QWidgetAction, tagged
        with its severity so the theme stylesheet colors its text
        (easy green, medium orange, hard red, and so on). Clicking an
        option closes the menu first and only then reports the choice,
        so the synchronous save triggered by the signal can never
        interfere with the menu closing.
        """
        menu = QMenu(self)
        menu.setObjectName("attemptEditorMenu")
        menu.setMinimumWidth(button.width())
        for label, value, severity in options:
            option_button = QPushButton(label)
            option_button.setObjectName("menuOption")
            option_button.setProperty("severity", severity)
            option_button.setMinimumWidth(button.width() - 16)
            option_button.clicked.connect(
                lambda _checked=False, v=value, m=menu: self._pick(m, choose, v)
            )
            action = QWidgetAction(menu)
            action.setDefaultWidget(option_button)
            menu.addAction(action)
        self._open_menu = menu
        menu.popup(button.mapToGlobal(QPoint(0, button.height())))

    @staticmethod
    def _pick(menu: QMenu, choose, value) -> None:
        menu.close()
        choose(value)

    def _choose_difficulty(self, value) -> None:
        if value == self._difficulty:
            return
        self._difficulty = value
        self._refresh_editors()
        self.difficulty_changed.emit(self.attempt_id, value)

    def _choose_status(self, value) -> None:
        if value == self._status:
            return
        self._status = value
        self._refresh_editors()
        self.status_changed.emit(self.attempt_id, value)
