
from decimal import Decimal, InvalidOperation

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QFileDialog,
    QMessageBox,
    QScrollArea,
)

from database.db_manager import (
    DatabaseManager,
    DEFAULT_SETTINGS,
)


class SettingsPage(QWidget):

    def __init__(self, db=None):

        super().__init__()

        self.db = db or DatabaseManager()
        self.fields = {}

        self.setObjectName("mainContent")

        self.setup_ui()
        self.load_settings()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            28, 25, 28, 25
        )

        main_layout.setSpacing(15)

        title = QLabel("Settings")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Manage static information for all receipts."
        )
        subtitle.setObjectName("subtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Scrollable settings area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 8, 0)
        content_layout.setSpacing(18)

        # Company Information
        company_card = self.create_section(
            "Company Information",
            [
                ("company_name", "Company Name"),
                ("gst_number", "GST Number"),
                ("support_mobile", "Support Mobile"),
                ("support_email", "Support Email"),
            ]
        )

        content_layout.addWidget(company_card)
        
        # Tutor Information
        tutor_card = self.create_section(
            "Tutor Information",
               [("beneficiary_id", "Beneficiary ID"),
                ("beneficiary_name", "Beneficiary Name"),
                ("tutor_utr_number", "UTR Number"),
                ("bank_account", "Bank Account Number"),
                ("ifsc_code", "IFSC Code"),
                ("pan_number", "PAN Number"),
            ]
        )

        content_layout.addWidget(tutor_card)

        # Receipt Configuration
        receipt_card = self.create_section(
            "Receipt Configuration",
            [
                ("service_name", "Service Name"),
                ("gst_rate", "GST Rate (%)"),
                ("convenience_fee", "Convenience Fee"),
                ("payment_method", "Payment Method"),
                ("powered_by", "Powered By"),
            ]
        )

        content_layout.addWidget(receipt_card)
        
        # Invoice Configuration
        invoice_card = self.create_section(
            "Invoice Configuration",
            [
                ("invoice_number_mode", "Number Mode"),
                ("invoice_digits", "Minimum Digits"),
            ]
        )

        self.fields["invoice_number_mode"].setReadOnly(True)
        self.fields["invoice_digits"].setReadOnly(True)

        content_layout.addWidget(invoice_card)

        # Output Configuration
        output_card = QFrame()
        output_card.setObjectName("card")

        output_layout = QVBoxLayout(output_card)
        output_layout.setContentsMargins(
            20, 20, 20, 20
        )

        output_title = QLabel("Output Configuration")
        output_title.setObjectName("sectionTitle")

        output_layout.addWidget(output_title)
        output_layout.addWidget(QLabel("Output Folder"))

        folder_layout = QHBoxLayout()

        self.output_folder = QLineEdit()

        self.fields["output_folder"] = (
            self.output_folder
        )

        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(
            self.select_output_folder
        )

        folder_layout.addWidget(
            self.output_folder, 1
        )

        folder_layout.addWidget(browse_button)

        output_layout.addLayout(folder_layout)

        content_layout.addWidget(output_card)
        content_layout.addStretch()

        scroll.setWidget(content)

        main_layout.addWidget(scroll, 1)

        # Action Buttons
        button_layout = QHBoxLayout()

        reset_button = QPushButton("Reset Defaults")
        reset_button.setObjectName("secondaryButton")

        reset_button.clicked.connect(
            self.reset_settings
        )

        save_button = QPushButton("Save Settings")

        save_button.clicked.connect(
            self.save_settings
        )

        button_layout.addStretch()
        button_layout.addWidget(reset_button)
        button_layout.addWidget(save_button)

        main_layout.addLayout(button_layout)

    def create_section(self, title, fields):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        heading = QLabel(title)
        heading.setObjectName("sectionTitle")

        layout.addWidget(heading)

        form = QFormLayout()
        form.setSpacing(12)

        for key, label in fields:

            input_field = QLineEdit()

            self.fields[key] = input_field

            form.addRow(label, input_field)

        layout.addLayout(form)

        return card

    def load_settings(self):

        settings = self.db.get_settings()

        for key, field in self.fields.items():

            field.setText(
                settings.get(key, "")
            )

    def select_output_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Output Folder",
            self.output_folder.text()
        )

        if folder:

            self.output_folder.setText(folder)

    def save_settings(self):

        settings = {
            key: field.text().strip()
            for key, field in self.fields.items()
        }

        try:

            # Validate GST rate
            gst_text = settings["gst_rate"]

            if gst_text:

                gst_rate = Decimal(gst_text)

                if (
                    not gst_rate.is_finite()
                    or not 0 <= gst_rate <= 100
                ):

                    raise ValueError(
                        "GST rate must be between 0 and 100."
                    )

            # Validate convenience fee
            fee_text = settings["convenience_fee"]

            if fee_text:

                fee = Decimal(fee_text)

                if not fee.is_finite() or fee < 0:

                    raise ValueError(
                        "Convenience fee must be non-negative."
                    )

            self.db.save_settings(settings)

            QMessageBox.information(
                self,
                "Settings Saved",
                "Settings saved successfully."
            )

        except (InvalidOperation, ValueError) as error:

            QMessageBox.warning(
                self,
                "Invalid Settings",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Database Error",
                str(error)
            )

    def reset_settings(self):

        reply = QMessageBox.question(
            self,
            "Reset Settings",
            "Restore all default settings?"
        )

        if reply == QMessageBox.StandardButton.Yes:

            for key, field in self.fields.items():

                field.setText(
                    DEFAULT_SETTINGS.get(key, "")
                )
