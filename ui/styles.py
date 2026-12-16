
APP_STYLE = """
QMainWindow, QWidget#mainContent {
    background-color: #F4F6FA;
}

QWidget {
    font-family: "Segoe UI";
    font-size: 13px;
    color: #172033;
}

QFrame#sidebar {
    background-color: #172033;
    border: none;
}

QLabel#brand {
    color: white;
    font-size: 20px;
    font-weight: bold;
}

QLabel#sidebarText {
    color: #94A3B8;
    font-size: 11px;
}

QPushButton#navButton {
    background-color: transparent;
    color: #CBD5E1;
    text-align: left;
    padding: 13px;
    border: none;
    border-radius: 7px;
}

QPushButton#navButton:hover {
    background-color: #34415B;
    color: white;
}

QPushButton#navButton:checked {
    background-color: #6941C6;
    color: white;
}

QLabel#pageTitle {
    font-size: 28px;
    font-weight: bold;
}

QLabel#subtitle {
    color: #64748B;
}

QFrame#card {
    background-color: white;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}

QLabel#statValue {
    font-size: 30px;
    font-weight: bold;
}

QPushButton {
    background-color: #6941C6;
    color: white;
    padding: 11px 20px;
    border: none;
    border-radius: 7px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #5935AB;
}

QPushButton:disabled {
    background-color: #CBD5E1;
    color: #64748B;
}

QPushButton#stopButton {
    background-color: #DC2626;
}

QPushButton#stopButton:disabled {
    background-color: #CBD5E1;
}

QTableWidget {
    background-color: white;
    alternate-background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    gridline-color: #E2E8F0;
    border-radius: 7px;
    selection-background-color: #EDE9FE;
    selection-color: #172033;
}

QHeaderView::section {
    background-color: #F1F5F9;
    color: #334155;
    padding: 10px;
    border: none;
    font-weight: bold;
}

QProgressBar {
    background-color: #E2E8F0;
    border: none;
    border-radius: 6px;
    text-align: center;
    min-height: 15px;
}

QProgressBar::chunk {
    background-color: #6941C6;
    border-radius: 6px;
}
"""

APP_STYLE += """

QLabel#sectionTitle {
    font-size: 17px;
    font-weight: bold;
    color: #172033;
}

QLineEdit {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 10px;
    color: #172033;
    min-height: 18px;
}

QLineEdit:focus {
    border: 1px solid #6941C6;
}

QPushButton#secondaryButton {
    background-color: #FFFFFF;
    color: #334155;
    border: 1px solid #CBD5E1;
}

QPushButton#secondaryButton:hover {
    background-color: #F1F5F9;
}

QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollBar:vertical {
    background-color: #F1F5F9;
    width: 9px;
    border: none;
}

QScrollBar::handle:vertical {
    background-color: #CBD5E1;
    border-radius: 4px;
    min-height: 25px;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

"""
