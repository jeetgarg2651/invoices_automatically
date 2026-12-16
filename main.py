
import sys

from PySide6.QtWidgets import QApplication
from ui.dashboard import Dashboard


def main():

    app = QApplication(sys.argv)

    app.setApplicationName("Bulk Receipt Generator")
    app.setApplicationVersion("1.0.0")

    window = Dashboard()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
    