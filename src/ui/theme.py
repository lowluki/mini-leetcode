"""Application themes: color palettes and the QSS stylesheet.

The theme is deliberately simple and centralized in one place so that
all views look consistent and changing a palette is a single edit.
Two modes are available: "dark" (the default) and "light". The module
level color constants keep the dark palette values for backwards
compatibility with components that import them directly.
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
WARNING = "#f0883e"

DARK = "dark"
LIGHT = "light"

_PALETTES = {
    DARK: {
        "background": BACKGROUND,
        "panel": PANEL,
        "panel_hover": PANEL_HOVER,
        "border": BORDER,
        "accent": ACCENT,
        "accent_hover": ACCENT_DARK,
        "text": TEXT,
        "text_secondary": TEXT_SECONDARY,
        "success": SUCCESS,
        "failure": FAILURE,
        "warning": WARNING,
        "row_hover_border": ACCENT_DARK,
    },
    # Light theme: same teal accent family, darkened for contrast
    # against the light background.
    LIGHT: {
        "background": "#f6f8fa",
        "panel": "#ffffff",
        "panel_hover": "#eef2f5",
        "border": "#d0d7de",
        "accent": "#0f766e",
        "accent_hover": "#ccfbf1",
        "text": "#1f2328",
        "text_secondary": "#59636e",
        "success": "#1a7f37",
        "failure": "#cf222e",
        "warning": "#bc4c00",
        "row_hover_border": "#0f766e",
    },
}


def stylesheet(mode: str = DARK) -> str:
    """Return the QSS stylesheet for the whole application.

    ``mode`` is "dark" (the default, for backwards compatibility) or
    "light". Unknown values fall back to the dark theme.
    """
    colors = _PALETTES.get(mode, _PALETTES[DARK])
    background = colors["background"]
    panel = colors["panel"]
    panel_hover = colors["panel_hover"]
    border = colors["border"]
    accent = colors["accent"]
    accent_hover = colors["accent_hover"]
    text = colors["text"]
    text_secondary = colors["text_secondary"]
    failure = colors["failure"]
    success = colors["success"]
    warning = colors["warning"]
    row_hover_border = colors["row_hover_border"]

    return f"""
    QMainWindow, QWidget, QDialog {{
        background-color: {background};
        color: {text};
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
        color: {text};
        background-color: transparent;
    }}
    QLabel#taskDescription, QLabel#muted {{
        color: {text_secondary};
    }}
    QLabel#attemptsBadge {{
        background-color: transparent;
        border: 1px solid {border};
        border-radius: 12px;
        padding: 4px 12px;
        color: {text};
    }}
    QLabel#dialogTitle {{
        font-size: 18px;
        font-weight: bold;
    }}
    QLabel#summaryLabel {{
        background-color: {panel};
        border: 1px solid {border};
        border-radius: 10px;
        padding: 12px 16px;
    }}
    QLabel#errorMessage {{
        color: {failure};
    }}
    QListWidget#errorList {{
        background-color: {panel};
        border: 1px solid {border};
        border-radius: 10px;
        padding: 8px;
        color: {text_secondary};
    }}
    QListWidget#errorList::item {{
        padding: 4px 6px;
    }}
    QFrame#header {{
        background-color: {panel};
        border-bottom: 1px solid {border};
    }}
    /* Task and attempt rows share one bright panel style so both
       views look identical in either theme. */
    QFrame#taskRow, QFrame#attemptRow {{
        background-color: {panel};
        border: 1px solid {border};
        border-radius: 10px;
        color: {text};
    }}
    QFrame#taskRow QLabel, QFrame#attemptRow QLabel {{
        background-color: transparent;
    }}
    QFrame#taskRow:hover {{
        background-color: {panel_hover};
        border-color: {row_hover_border};
    }}
    QFrame#taskRow:focus {{
        background-color: {panel_hover};
        border: 1px solid {accent};
    }}
    QLabel#attemptNumber {{
        color: {text_secondary};
        font-weight: bold;
    }}
    /* Attempt editors are pill buttons opening a QMenu; the severity
       property colors the button and each menu option (easy green,
       medium orange, hard red, success green, failed red). */
    QPushButton#difficultyButton, QPushButton#statusButton {{
        background-color: transparent;
        border: 1px solid {text_secondary};
        border-radius: 12px;
        padding: 4px 12px;
        color: {text_secondary};
    }}
    QPushButton#difficultyButton:hover, QPushButton#statusButton:hover {{
        background-color: {panel_hover};
    }}
    QPushButton#difficultyButton[severity="easy"],
    QPushButton#statusButton[severity="success"] {{
        border-color: {success};
        color: {success};
    }}
    QPushButton#difficultyButton[severity="medium"] {{
        border-color: {warning};
        color: {warning};
    }}
    QPushButton#difficultyButton[severity="hard"],
    QPushButton#statusButton[severity="failed"] {{
        border-color: {failure};
        color: {failure};
    }}
    QMenu#attemptEditorMenu {{
        background-color: {panel};
        border: 1px solid {border};
        border-radius: 10px;
        padding: 6px;
    }}
    QPushButton#menuOption {{
        background-color: transparent;
        border: none;
        border-radius: 6px;
        padding: 6px 12px;
        text-align: left;
        color: {text_secondary};
        font-weight: bold;
    }}
    QPushButton#menuOption:hover {{
        background-color: {panel_hover};
    }}
    QPushButton#menuOption[severity="easy"],
    QPushButton#menuOption[severity="success"] {{
        color: {success};
    }}
    QPushButton#menuOption[severity="medium"] {{
        color: {warning};
    }}
    QPushButton#menuOption[severity="hard"],
    QPushButton#menuOption[severity="failed"] {{
        color: {failure};
    }}
    QPushButton {{
        background-color: {panel};
        color: {text};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 8px 16px;
    }}
    QPushButton:hover {{
        background-color: {panel_hover};
        border-color: {accent};
    }}
    QPushButton#accentButton, QPushButton#okButton {{
        background-color: transparent;
        color: {accent};
        border: 1px solid {accent};
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: bold;
    }}
    QPushButton#accentButton:hover, QPushButton#okButton:hover {{
        background-color: {accent_hover};
    }}
    QPushButton#backButton {{
        background-color: transparent;
        color: {accent};
        border: none;
        padding: 4px 0;
        font-size: 15px;
        text-align: left;
    }}
    QPushButton#backButton:hover {{
        color: {text};
    }}
    QComboBox {{
        background-color: {panel};
        color: {text};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 4px 10px;
    }}
    QComboBox:hover {{
        border-color: {accent};
    }}
    QComboBox QAbstractItemView {{
        background-color: {panel};
        color: {text};
        selection-background-color: {accent_hover};
        selection-color: {text};
    }}
    QScrollArea {{
        border: none;
        background-color: transparent;
    }}
    QScrollBar:vertical {{
        background-color: {background};
        width: 10px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background-color: {border};
        border-radius: 5px;
        min-height: 30px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    """
