"""Single attempt row widget for the attempt history view."""

from datetime import datetime

from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel

from src.ui.theme import FAILURE, PANEL, SUCCESS, TEXT_SECONDARY

# Amber for the medium difficulty badge; the theme has no warning color yet.
MEDIUM_COLOR = "#d29922"

_DIFFICULTY_COLORS = {
    "easy": SUCCESS,
    "medium": MEDIUM_COLOR,
    "hard": FAILURE,
}


def _format_date(value) -> str:
    """Format an attempt date; accepts a datetime or a ready string."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M")
    return str(value) if value else "—"


class AttemptRow(QFrame):
    """A single attempt row: number, date, difficulty badge and status."""

    def __init__(self, number, difficulty, is_successful, created_at, parent=None):
        super().__init__(parent)
        self.setObjectName("attemptRow")

        number_label = QLabel(f"#{number}")
        number_label.setObjectName("muted")
        number_label.setStyleSheet("font-weight: bold;")

        date_label = QLabel(_format_date(created_at))

        difficulty_text = difficulty if difficulty else "—"
        difficulty_color = _DIFFICULTY_COLORS.get(difficulty, TEXT_SECONDARY)
        difficulty_label = QLabel(difficulty_text)
        difficulty_label.setStyleSheet(
            f"background-color: {PANEL};"
            f"border: 1px solid {difficulty_color};"
            "border-radius: 12px;"
            "padding: 4px 12px;"
            f"color: {difficulty_color};"
        )

        if is_successful is True:
            status_text, status_color = "✓ Success", SUCCESS
        elif is_successful is False:
            status_text, status_color = "✗ Failed", FAILURE
        else:
            status_text, status_color = "— No status", TEXT_SECONDARY
        status_label = QLabel(status_text)
        status_label.setStyleSheet(f"color: {status_color};")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setSpacing(16)
        layout.addWidget(number_label)
        layout.addWidget(date_label, stretch=1)
        layout.addWidget(difficulty_label)
        layout.addWidget(status_label)
