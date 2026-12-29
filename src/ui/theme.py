"""Dark application theme: color constants and the QSS stylesheet.

The theme is deliberately simple and centralized in one place so that
all views look consistent and changing the palette is a single edit.
"""

# Color palette (dark theme with a teal accent).
BACKGROUND = "#14181d"
PANEL = "#1b2129"
PANEL_HOVER = "#222a35"
BORDER = "#2a333f"
ACCENT = "#2dd4bf"
ACCENT_DARK = "#134e4a"
TEXT = "#e6edf3"
TEXT_SECONDARY = "#9aa7b4"
SUCCESS = "#3fb950"
FAILURE = "#f85149"


def stylesheet() -> str:
    """Return the QSS stylesheet for the whole application."""
    return f"""
    QMainWindow, QWidget {{
        background-color: {BACKGROUND};
        color: {TEXT};
        font-family: "Segoe UI", "DejaVu Sans", sans-serif;
        font-size: 14px;
    }}
    QLabel {{
        background-color: transparent;
    }}
    QLabel#appTitle {{
        font-size: 22px;
        font-weight: bold;
    }}
    QLabel#viewTitle {{
        font-size: 20px;
        font-weight: bold;
    }}
    QLabel#taskName {{
        font-size: 16px;
        font-weight: bold;
    }}
    QLabel#taskDescription, QLabel#muted {{
        color: {TEXT_SECONDARY};
    }}
    QLabel#attemptsBadge {{
        background-color: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 4px 12px;
        color: {TEXT};
    }}
    QFrame#header {{
        background-color: {PANEL};
        border-bottom: 1px solid {BORDER};
    }}
    QFrame#taskRow, QFrame#attemptRow {{
        background-color: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 10px;
    }}
    QFrame#taskRow:hover {{
        background-color: {PANEL_HOVER};
        border-color: {ACCENT_DARK};
    }}
    QPushButton#accentButton {{
        background-color: transparent;
        color: {ACCENT};
        border: 1px solid {ACCENT};
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: bold;
    }}
    QPushButton#accentButton:hover {{
        background-color: {ACCENT_DARK};
    }}
    QPushButton#backButton {{
        background-color: transparent;
        color: {ACCENT};
        border: none;
        padding: 4px 0;
        font-size: 15px;
        text-align: left;
    }}
    QPushButton#backButton:hover {{
        color: {TEXT};
    }}
    QScrollArea {{
        border: none;
        background-color: transparent;
    }}
    QScrollBar:vertical {{
        background-color: {BACKGROUND};
        width: 10px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background-color: {BORDER};
        border-radius: 5px;
        min-height: 30px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    """
