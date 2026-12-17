
from pathlib import Path
from database.db_manager import DatabaseManager
from ui.settings import SettingsPage

from core.excel_reader import ExcelReader

from PySide6.QtWidgets import (
    QTableWidgetItem,
    QAbstractItemView,
)
from PySide6.QtCore import Qt, QThread, Signal, Slot, QUrl
from PySide6.QtGui import QDesktopServices
from core.bulk_processor import BulkProcessor
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QTableWidget,
    QHeaderView,
    QProgressBar,
    QFileDialog,
    QStackedWidget,
    QButtonGroup,
    QMessageBox,
)

from ui.styles import APP_STYLE


class ReceiptWorker(QThread):
    progress = Signal(object)
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, records, parent=None):
        super().__init__(parent)
        self.records = records

    def run(self):
        try:
            processor = BulkProcessor()

            def report(summary):
                self.progress.emit(summary)
                if self.isInterruptionRequested():
                    processor.stop()

            if self.isInterruptionRequested():
                self.completed.emit(dict(total=len(self.records), processed=0,
                    successful=0, skipped=0, failed=0, stopped=True,
                    output_folder="", errors=[]))
                return
            result = processor.process(self.records, progress_callback=report)
            self.completed.emit(result)
        except Exception as error:
            self.failed.emit(str(error))


class Dashboard(QMainWindow):

    def __init__(self):
        super().__init__()

        self.excel_path = None
        self.worker = None
        self.output_folder = None
        self.db = DatabaseManager()
        self.excel_headers = []
        self.excel_records = []

        self.setWindowTitle("Bulk Receipt Generator")
        self.resize(1250, 800)
        self.setMinimumSize(950, 650)
        self.setStyleSheet(APP_STYLE)

        self.setup_ui()

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.pages = QStackedWidget()

        self.pages.addWidget(self.create_dashboard())
        self.settings_page = SettingsPage(self.db)

        self.pages.addWidget(self.settings_page)
        self.pages.addWidget(
            self.create_placeholder("Generation History")
        )

        main_layout.addWidget(self.create_sidebar())
        main_layout.addWidget(self.pages, 1)

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(18, 25, 18, 20)
        layout.setSpacing(12)

        brand = QLabel("Receipt Generator")
        brand.setObjectName("brand")

        layout.addWidget(brand)
        layout.addSpacing(25)

        heading = QLabel("WORKSPACE")
        heading.setObjectName("sidebarText")
        layout.addWidget(heading)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        navigation = [
            "Dashboard",
            "Settings",
            "History",
        ]

        for index, name in enumerate(navigation):

            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)

            self.nav_group.addButton(button, index)

            button.clicked.connect(
                lambda checked=False, i=index:
                self.pages.setCurrentIndex(i)
            )

            layout.addWidget(button)

            if index == 0:
                button.setChecked(True)

        layout.addStretch()

        version = QLabel("Version 1.0.0")
        version.setObjectName("sidebarText")
        layout.addWidget(version)

        return sidebar

    def create_dashboard(self):

        page = QWidget()
        page.setObjectName("mainContent")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 25, 28, 25)
        layout.setSpacing(18)

        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Upload Excel files and generate receipts in bulk."
        )
        subtitle.setObjectName("subtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Upload section
        upload_card = QFrame()
        upload_card.setObjectName("card")

        upload_layout = QVBoxLayout(upload_card)
        upload_layout.setContentsMargins(20, 20, 20, 20)

        upload_title = QLabel("Upload Excel File")
        upload_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        upload_title.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )

        self.file_label = QLabel("No file selected")
        self.file_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.file_label.setObjectName("subtitle")

        self.browse_button = QPushButton("Browse Excel File")
        self.browse_button.clicked.connect(self.select_file)

        upload_layout.addWidget(upload_title)
        upload_layout.addWidget(self.file_label)
        upload_layout.addWidget(
            self.browse_button,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(upload_card)

        # Statistics
        stats_layout = QHBoxLayout()

        total_card, self.total_label = self.create_stat_card(
            "Total Records", "0"
        )

        generated_card, self.generated_label = (
            self.create_stat_card("Generated", "0")
        )

        failed_card, self.failed_label = self.create_stat_card(
            "Failed", "0"
        )

        stats_layout.addWidget(total_card)
        stats_layout.addWidget(generated_card)
        skipped_card, self.skipped_label = self.create_stat_card("Skipped", "0")
        stats_layout.addWidget(skipped_card)
        stats_layout.addWidget(failed_card)

        layout.addLayout(stats_layout)

        # Excel preview
        preview_title = QLabel("Excel Data Preview")
        preview_title.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )

        layout.addWidget(preview_title)

        self.table = QTableWidget()
        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Date & Time",
            "Mobile",
            "Amount",
            "Bene Name",
            "Order ID",
            "UTR",
            "Request ID",
        ])

        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSortingEnabled(False)
        

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.table, 1)

        # Progress
        self.progress_label = QLabel(
            "Ready to generate receipts"
        )

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        layout.addWidget(self.progress_label)
        layout.addWidget(self.progress_bar)

        # Action buttons
        button_layout = QHBoxLayout()

        self.generate_button = QPushButton(
            "Generate Receipts"
        )
        self.generate_button.setEnabled(False)
        self.generate_button.clicked.connect(
            self.generate_receipts
        )

        self.stop_button = QPushButton("Stop")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setEnabled(False)

        self.stop_button.clicked.connect(self.stop_generation)
        self.output_button = QPushButton("Open Output Folder")
        self.output_button.setEnabled(False)
        self.output_button.clicked.connect(self.open_output_folder)
        button_layout.addWidget(self.output_button)
        button_layout.addStretch()
        button_layout.addWidget(self.generate_button)
        button_layout.addWidget(self.stop_button)

        layout.addLayout(button_layout)

        return page

    def create_stat_card(self, title, value):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 15, 18, 15)

        title_label = QLabel(title)
        title_label.setObjectName("subtitle")

        value_label = QLabel(value)
        value_label.setObjectName("statValue")

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card, value_label

    def create_placeholder(self, title):

        page = QWidget()
        page.setObjectName("mainContent")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 25, 28, 25)

        heading = QLabel(title)
        heading.setObjectName("pageTitle")

        layout.addWidget(heading)
        layout.addWidget(QLabel("Under development"))
        layout.addStretch()

        return page

    
    def select_file(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Excel File",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if not file_path:
            return

        try:

            reader = ExcelReader(file_path)

            headers, records = reader.read()

            if not records:
                raise ValueError(
                    "No data records found in Excel file."
                )

            normalized = [" ".join(str(h).strip().lower().split()) for h in headers]
            if "bene name" not in normalized:
                raise ValueError("Required Excel column missing: Bene Name")
            if len(set(normalized)) != len(normalized):
                raise ValueError("Duplicate Excel column headers")

            self.excel_path = file_path
            self.excel_headers = headers
            self.excel_records = records

            self.file_label.setText(
                Path(file_path).name
            )

            self.file_label.setToolTip(file_path)

            self.load_excel_preview()

            self.total_label.setText(
                str(len(records))
            )

            self.generated_label.setText("0")
            self.failed_label.setText("0")
            self.skipped_label.setText("0")
            self.output_folder = None
            self.output_button.setEnabled(False)

            self.progress_bar.setValue(0)

            self.progress_label.setText(
                f"{len(records)} records loaded successfully."
            )

            self.generate_button.setEnabled(True)

        except Exception as error:

            QMessageBox.critical(
                self,
                "Excel Upload Error",
                str(error)
            )
    
    
    
    def load_excel_preview(self):

        self.table.setUpdatesEnabled(False)

        try:

            self.table.clear()

            self.table.setColumnCount(
                len(self.excel_headers)
            )

            self.table.setHorizontalHeaderLabels(
                self.excel_headers
            )

            # Limit preview for better UI performance
            preview_limit = 1000

            preview_records = self.excel_records[
                :preview_limit
            ]

            self.table.setRowCount(
                len(preview_records)
            )

            for row_index, row_data in enumerate(
                preview_records
            ):

                for column_index, value in enumerate(
                    row_data
                ):

                    if column_index >= len(self.excel_headers):
                        break

                    item = QTableWidgetItem(value)

                    self.table.setItem(
                        row_index,
                        column_index,
                        item
                    )

            self.table.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeMode.Interactive
            )

            self.table.resizeColumnsToContents()

            for column in range(self.table.columnCount()):

                width = self.table.columnWidth(column)

                self.table.setColumnWidth(
                    column,
                    min(max(width, 100), 300)
                )

        finally:

            self.table.setUpdatesEnabled(True)


    def generate_receipts(self):
        if self.worker is not None or not self.excel_records:
            return
        records = [dict(zip(self.excel_headers, row)) for row in self.excel_records]
        self.generated_label.setText("0")
        self.skipped_label.setText("0")
        self.failed_label.setText("0")
        self.progress_bar.setValue(0)
        self.progress_label.setText("Generating draft receipts...")
        self.output_folder = None
        self.output_button.setEnabled(False)
        self.generate_button.setEnabled(False)
        self.browse_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.settings_page.setEnabled(False)
        self.worker = ReceiptWorker(records, self)
        self.worker.progress.connect(self.update_progress)
        self.worker.completed.connect(self.generation_completed)
        self.worker.failed.connect(self.generation_failed)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()

    @Slot(object)
    def update_progress(self, summary):
        total = summary["total"]
        processed = summary["processed"]
        self.progress_bar.setValue(int(processed * 100 / total) if total else 0)
        self.generated_label.setText(str(summary["successful"]))
        self.skipped_label.setText(str(summary["skipped"]))
        self.failed_label.setText(str(summary["failed"]))
        prefix = "Stopping..." if self.worker and self.worker.isInterruptionRequested() else "Processing"
        self.progress_label.setText(f"{prefix} {processed}/{total} records")
        self.output_folder = summary.get("output_folder") or None

    def stop_generation(self):
        if self.worker is not None:
            self.worker.requestInterruption()
            self.stop_button.setEnabled(False)
            self.progress_label.setText("Stopping after current record...")

    @Slot(object)
    def generation_completed(self, summary):
        self.update_progress(summary)
        status = "Stopped" if summary["stopped"] else "Completed"
        self.progress_label.setText(f"{status}: {summary['processed']}/{summary['total']} processed")
        self.stop_button.setEnabled(False)
        message = (f"Generated: {summary['successful']}\n"
                   f"Skipped: {summary['skipped']}\n"
                   f"Failed: {summary['failed']}\n"
                   f"Unprocessed: {summary['total'] - summary['processed']}\n"
                   f"Output: {self.output_folder or 'None'}")
        if summary.get("errors"):
            message += "\n\nFirst errors:\n" + "\n".join(
                f"Record {e['record']}: {e['error']}" for e in summary["errors"][:5])
        QMessageBox.information(self, status, message)

    @Slot(str)
    def generation_failed(self, error):
        self.progress_label.setText("Generation failed")
        self.stop_button.setEnabled(False)
        QMessageBox.critical(self, "Generation Error", error)

    @Slot()
    def worker_finished(self):
        worker = self.worker
        self.worker = None
        self.generate_button.setEnabled(bool(self.excel_records))
        self.browse_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.settings_page.setEnabled(True)
        self.output_button.setEnabled(bool(self.output_folder))
        if worker is not None:
            worker.deleteLater()

    def open_output_folder(self):
        if self.output_folder:
            folder = Path(self.output_folder).resolve()
            if not folder.is_dir() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder))):
                QMessageBox.warning(self, "Output Folder", "Unable to open output folder.")

    def closeEvent(self, event):
        if self.worker is not None:
            self.stop_generation()
            event.ignore()
            return
        super().closeEvent(event)
