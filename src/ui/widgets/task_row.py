"""Reusable task row widget for the task list.

A row shows the task name and a one-line elided description on the left
and the attempts badge on the right. It emits clicked(task_id) on mouse
click and on Enter/Space when focused.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from src.ui.theme import ACCENT, ACCENT_DARK, BORDER, PANEL, PANEL_HOVER


def attempts_label(count: int) -> str:
    """Return the attempts badge label with correct pluralization."""
    word = "attempt" if count == 1 else "attempts"
    return f"↻ {count} {word}"


class _ElidedLabel(QLabel):
    """Label that elides its text to a single line with an ellipsis."""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self._full_text = text
        self.setToolTip(text)
        self.setWordWrap(False)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        elided = self.fontMetrics().elidedText(
            self._full_text, Qt.TextElideMode.ElideRight, self.width()
        )
        super().setText(elided)


class TaskRow(QFrame):
    """A single task row: name and description on the left, attempt count on the right."""

    clicked = Signal(int)

    def __init__(self, task_id: int, name: str, description: str, attempts_count: int, parent=None):
        super().__init__(parent)
        self._task_id = task_id
        self.setObjectName("taskRow")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setStyleSheet(
            f"""
            QFrame#taskRow {{
                background-color: {PANEL};
                border: 1px solid {BORDER};
                border-radius: 10px;
            }}
            QFrame#taskRow:hover {{
                background-color: {PANEL_HOVER};
                border-color: {ACCENT_DARK};
            }}
            QFrame#taskRow:focus {{
                background-color: {PANEL_HOVER};
                border: 1px solid {ACCENT};
            }}
            """
        )

        name_label = QLabel(name)
        name_label.setObjectName("taskName")
        name_label.setToolTip(name)

        description_label = _ElidedLabel(description or "")
        description_label.setObjectName("taskDescription")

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

    @property
    def task_id(self) -> int:
        """Database id of the task shown in this row."""
        return self._task_id

    def mousePressEvent(self, event):
        """Clicking anywhere on the row selects the task."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.setFocus()
            self.clicked.emit(self._task_id)
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        """Enter or Space selects the focused task."""
        if event.key() in (
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
            Qt.Key.Key_Space,
        ):
            self.clicked.emit(self._task_id)
            event.accept()
            return
        super().keyPressEvent(event)
