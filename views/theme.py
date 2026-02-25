"""Módulo de temas (Light/Dark mode) da aplicação."""

_dark_mode = False


def is_dark_mode():
    return _dark_mode


def set_dark_mode(value):
    global _dark_mode
    _dark_mode = value


def get_global_stylesheet(dark=False):
    """Retorna o stylesheet global baseado no tema."""
    return _DARK_GLOBAL if dark else _LIGHT_GLOBAL


def get_sidebar_stylesheet(dark=False):
    """Retorna o stylesheet da sidebar."""
    return _DARK_SIDEBAR if dark else _LIGHT_SIDEBAR


def get_header_stylesheet(dark=False):
    if dark:
        return """
            QLabel {
                color: #cdd6f4;
                font-size: 18px;
                font-weight: bold;
                padding: 20px;
                background-color: #0a0a14;
            }
        """
    return """
        QLabel {
            color: white;
            font-size: 18px;
            font-weight: bold;
            padding: 20px;
            background-color: #1a252f;
        }
    """


def get_subtitle_stylesheet(dark=False):
    if dark:
        return """
            QLabel {
                color: #a6adc8;
                font-size: 12px;
                padding: 5px 20px 15px 20px;
                background-color: #0a0a14;
            }
        """
    return """
        QLabel {
            color: #bdc3c7;
            font-size: 12px;
            padding: 5px 20px 15px 20px;
            background-color: #1a252f;
        }
    """


def get_version_stylesheet(dark=False):
    if dark:
        return "QLabel { color: #585b70; font-size: 10px; padding: 10px; }"
    return "QLabel { color: #7f8c8d; font-size: 10px; padding: 10px; }"


def get_toggle_stylesheet(dark=False):
    if dark:
        return """
            QPushButton {
                background-color: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 5px;
                padding: 8px 15px;
                margin: 5px 10px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #45475a;
            }
        """
    return """
        QPushButton {
            background-color: rgba(255, 255, 255, 0.1);
            color: white;
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 5px;
            padding: 8px 15px;
            margin: 5px 10px;
            font-size: 12px;
        }
        QPushButton:hover {
            background-color: rgba(255, 255, 255, 0.2);
        }
    """


# ── Light Theme ──────────────────────────────────────────────────────────

_LIGHT_GLOBAL = """
    QMainWindow, QDialog {
        background-color: #ecf0f1;
    }
    QWidget {
        color: #2c3e50;
    }
    QGroupBox {
        font-weight: bold;
        border: 1px solid #bdc3c7;
        border-radius: 5px;
        margin-top: 10px;
        padding-top: 10px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
    }
    QTableWidget {
        gridline-color: #dee2e6;
        border: 1px solid #bdc3c7;
        border-radius: 5px;
        background-color: white;
        alternate-background-color: #f8f9fa;
    }
    QTableWidget::item {
        padding: 5px;
    }
    QTableWidget::item:selected {
        background-color: #3498db;
        color: white;
    }
    QHeaderView::section {
        background-color: #3498db;
        color: white;
        padding: 8px;
        border: none;
        font-weight: bold;
    }
    QComboBox {
        padding: 5px 10px;
        border: 1px solid #bdc3c7;
        border-radius: 3px;
        background-color: white;
    }
    QComboBox:hover {
        border-color: #3498db;
    }
    QComboBox QAbstractItemView {
        background-color: white;
        selection-background-color: #3498db;
        selection-color: white;
    }
    QLineEdit {
        padding: 5px 10px;
        border: 1px solid #bdc3c7;
        border-radius: 3px;
        background-color: white;
    }
    QLineEdit:focus {
        border-color: #3498db;
    }
    QPushButton {
        padding: 8px 15px;
        border-radius: 5px;
        border: 1px solid #bdc3c7;
        background-color: white;
    }
    QPushButton:hover {
        background-color: #ecf0f1;
    }
    QDateEdit {
        padding: 5px 10px;
        border: 1px solid #bdc3c7;
        border-radius: 3px;
        background-color: white;
    }
    QSpinBox {
        padding: 5px 10px;
        border: 1px solid #bdc3c7;
        border-radius: 3px;
        background-color: white;
    }
    QCheckBox {
        spacing: 8px;
    }
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
    }
    QScrollArea {
        border: none;
        background-color: transparent;
    }
    *[cssClass="info-label"] {
        color: #7f8c8d;
        font-style: italic;
    }
    QFrame[cssClass="presenca-frame"] {
        background-color: #f8f9fa;
        border-radius: 5px;
        padding: 5px;
        margin: 2px;
    }
"""

_LIGHT_SIDEBAR = """
    QFrame {
        background-color: #2c3e50;
    }
    QPushButton {
        background-color: transparent;
        color: white;
        border: none;
        padding: 15px 20px;
        text-align: left;
        font-size: 14px;
    }
    QPushButton:hover {
        background-color: #34495e;
    }
    QPushButton:checked {
        background-color: #3498db;
    }
"""

# ── Dark Theme ───────────────────────────────────────────────────────────

_DARK_GLOBAL = """
    QMainWindow, QDialog {
        background-color: #1e1e2e;
    }
    QWidget {
        color: #cdd6f4;
    }
    QLabel {
        color: #cdd6f4;
    }
    QGroupBox {
        font-weight: bold;
        border: 1px solid #45475a;
        border-radius: 5px;
        margin-top: 10px;
        padding-top: 10px;
        color: #cdd6f4;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
        color: #cdd6f4;
    }
    QTableWidget {
        gridline-color: #45475a;
        border: 1px solid #45475a;
        border-radius: 5px;
        background-color: #313244;
        alternate-background-color: #2a2a3c;
        color: #cdd6f4;
    }
    QTableWidget::item {
        padding: 5px;
        color: #cdd6f4;
    }
    QTableWidget::item:selected {
        background-color: #45475a;
        color: #cdd6f4;
    }
    QHeaderView::section {
        background-color: #45475a;
        color: #cdd6f4;
        padding: 8px;
        border: none;
        font-weight: bold;
    }
    QComboBox {
        padding: 5px 10px;
        border: 1px solid #45475a;
        border-radius: 3px;
        background-color: #313244;
        color: #cdd6f4;
    }
    QComboBox:hover {
        border-color: #89b4fa;
    }
    QComboBox QAbstractItemView {
        background-color: #313244;
        color: #cdd6f4;
        selection-background-color: #45475a;
        selection-color: #cdd6f4;
    }
    QComboBox::drop-down {
        border: none;
    }
    QLineEdit {
        padding: 5px 10px;
        border: 1px solid #45475a;
        border-radius: 3px;
        background-color: #313244;
        color: #cdd6f4;
    }
    QLineEdit:focus {
        border-color: #89b4fa;
    }
    QPushButton {
        padding: 8px 15px;
        border-radius: 5px;
        border: 1px solid #45475a;
        background-color: #313244;
        color: #cdd6f4;
    }
    QPushButton:hover {
        background-color: #45475a;
    }
    QDateEdit {
        padding: 5px 10px;
        border: 1px solid #45475a;
        border-radius: 3px;
        background-color: #313244;
        color: #cdd6f4;
    }
    QDateEdit::drop-down {
        border: none;
    }
    QSpinBox {
        padding: 5px 10px;
        border: 1px solid #45475a;
        border-radius: 3px;
        background-color: #313244;
        color: #cdd6f4;
    }
    QCheckBox {
        spacing: 8px;
        color: #cdd6f4;
    }
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 2px solid #45475a;
        border-radius: 3px;
        background-color: #313244;
    }
    QCheckBox::indicator:checked {
        background-color: #89b4fa;
        border-color: #89b4fa;
    }
    QScrollArea {
        border: none;
        background-color: transparent;
    }
    QCalendarWidget {
        background-color: #313244;
    }
    QCalendarWidget QAbstractItemView {
        background-color: #313244;
        color: #cdd6f4;
        selection-background-color: #89b4fa;
        selection-color: #1e1e2e;
    }
    QCalendarWidget QWidget#qt_calendar_navigationbar {
        background-color: #45475a;
    }
    QCalendarWidget QToolButton {
        color: #cdd6f4;
        background-color: transparent;
    }
    QCalendarWidget QSpinBox {
        background-color: #313244;
        color: #cdd6f4;
    }
    QToolTip {
        background-color: #313244;
        color: #cdd6f4;
        border: 1px solid #45475a;
        padding: 4px;
    }
    QMessageBox {
        background-color: #1e1e2e;
    }
    *[cssClass="info-label"] {
        color: #a6adc8;
        font-style: italic;
    }
    QFrame[cssClass="presenca-frame"] {
        background-color: #313244;
        border-radius: 5px;
        padding: 5px;
        margin: 2px;
    }
    QScrollBar:vertical {
        background-color: #1e1e2e;
        width: 12px;
        border: none;
    }
    QScrollBar::handle:vertical {
        background-color: #45475a;
        border-radius: 6px;
        min-height: 20px;
    }
    QScrollBar::handle:vertical:hover {
        background-color: #585b70;
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    QScrollBar:horizontal {
        background-color: #1e1e2e;
        height: 12px;
        border: none;
    }
    QScrollBar::handle:horizontal {
        background-color: #45475a;
        border-radius: 6px;
        min-width: 20px;
    }
    QScrollBar::handle:horizontal:hover {
        background-color: #585b70;
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }
"""

_DARK_SIDEBAR = """
    QFrame {
        background-color: #11111b;
    }
    QPushButton {
        background-color: transparent;
        color: #cdd6f4;
        border: none;
        padding: 15px 20px;
        text-align: left;
        font-size: 14px;
    }
    QPushButton:hover {
        background-color: #313244;
    }
    QPushButton:checked {
        background-color: #89b4fa;
        color: #1e1e2e;
    }
"""
