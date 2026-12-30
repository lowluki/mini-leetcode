"""Single attempt row widget for the attempt history view."""

from datetime import datetime

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel

# Severity names for the combo editors; the actual colors live in the
# theme stylesheet (see QComboBox#difficultyCombo[severity=...] rules in
# theme.py), so both themes restyle the editors automatically.
_DIFFICULTY_SEVERITIES = {"easy": "easy", "medium": "medium", "hard": "hard"}
_STATUS_SEVERITIES = {True: "success", False: "failed"}


def _format_date(value) -> str:
    """Format an attempt date; accepts a datetime or a ready string."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M")
    return str(value) if value else "—"


class AttemptRow(QFrame):
    """A single attempt row: number, date, difficulty and status editors.

    Difficulty and status are combo boxes the user can change with the
    mouse. A user change emits difficulty_changed(attempt_id, difficulty)
    with difficulty in {None, "easy", "medium", "hard"} (exact lowercase
    enum values) or status_changed(attempt_id, is_successful) with
    is_successful in {None, True, False}. Setting the initial values in
    the constructor never emits a signal.
    """

    difficulty_changed = Signal(int, object)
    status_changed = Signal(int, object)

    def __init__(
        self, attempt_id, number, difficulty, is_successful, created_at, parent=None
    ):
        super().__init__(parent)
        self.setObjectName("attemptRow")
        self.attempt_id = attempt_id

        number_label = QLabel(f"#{number}")
        number_label.setObjectName("attemptNumber")

        date_label = QLabel(_format_date(created_at))

        self._difficulty_combo = QComboBox()
        self._difficulty_combo.setObjectName("difficultyCombo")
        self._difficulty_combo.setToolTip("Difficulty")
        for text, value in (
            ("—", None),
            ("easy", "easy"),
            ("medium", "medium"),
            ("hard", "hard"),
        ):
            self._difficulty_combo.addItem(text, value)
        self._difficulty_combo.setFixedWidth(120)

        self._status_combo = QComboBox()
        self._status_combo.setObjectName("statusCombo")
        self._status_combo.setToolTip("Status")
        for text, value in (
            ("No status", None),
            ("Success", True),
            ("Failed", False),
        ):
            self._status_combo.addItem(text, value)
        self._status_combo.setFixedWidth(140)

        # Set the initial values before connecting the signals, so that
        # programmatic setup never looks like a user edit.
        self._set_combo_value(self._difficulty_combo, difficulty)
        self._set_combo_value(self._status_combo, is_successful)
        self._last_difficulty = self._difficulty_combo.currentData()
        self._last_status = self._status_combo.currentData()
        self._refresh_severity()

        # "activated" fires only for user choices, never for the
        # programmatic setup above.
        self._difficulty_combo.activated.connect(self._on_difficulty_activated)
        self._status_combo.activated.connect(self._on_status_activated)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setSpacing(16)
        layout.addWidget(number_label)
        layout.addWidget(date_label, stretch=1)
        layout.addWidget(self._difficulty_combo)
        layout.addWidget(self._status_combo)

    @staticmethod
    def _set_combo_value(combo: QComboBox, value) -> None:
        index = combo.findData(value)
        combo.setCurrentIndex(index if index >= 0 else 0)

    def _refresh_severity(self) -> None:
        """Tag each editor with its severity for the theme stylesheet."""
        difficulty = self._difficulty_combo.currentData()
        self._set_severity(
            self._difficulty_combo, _DIFFICULTY_SEVERITIES.get(difficulty, "none")
        )
        status = self._status_combo.currentData()
        self._set_severity(
            self._status_combo, _STATUS_SEVERITIES.get(status, "none")
        )

    @staticmethod
    def _set_severity(combo: QComboBox, severity: str) -> None:
        combo.setProperty("severity", severity)
        # Dynamic property changes need a style repolish to take effect.
        combo.style().unpolish(combo)
        combo.style().polish(combo)
        combo.update()

    def _on_difficulty_activated(self, _index: int) -> None:
        value = self._difficulty_combo.currentData()
        if value == self._last_difficulty:
            self._difficulty_combo.hidePopup()
            return
        self._last_difficulty = value
        self._defer_edit(
            self._difficulty_combo,
            lambda: self.difficulty_changed.emit(self.attempt_id, value),
        )

    def _on_status_activated(self, _index: int) -> None:
        value = self._status_combo.currentData()
        if value == self._last_status:
            self._status_combo.hidePopup()
            return
        self._last_status = value
        self._defer_edit(
            self._status_combo,
            lambda: self.status_changed.emit(self.attempt_id, value),
        )

    def _defer_edit(self, combo: QComboBox, emit_change) -> None:
        """Close the popup first, then restyle and report the edit.

        Restyling (style repolish) and the synchronous save triggered
        by the emitted signal must not run while the combo popup is
        still closing: on some platforms that interferes with the
        popup's mouse grab, leaving the list stuck open until the
        user clicks elsewhere. Deferring to the next event-loop turn
        lets the popup finish closing first.
        """
        combo.hidePopup()

        def finish_edit() -> None:
            self._refresh_severity()
            emit_change()

        QTimer.singleShot(0, self, finish_edit)
