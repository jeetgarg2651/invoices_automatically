
import logging

from pathlib import Path
from datetime import datetime
from decimal import Decimal

from database.db_manager import DatabaseManager
from core.invoice_number import InvoiceNumberGenerator
from core.pdf_generator import PDFGenerator
from core.gst_calculator import GSTCalculator
from core.file_utils import receipt_filename


logger = logging.getLogger(__name__)


class BulkProcessor:

    def __init__(self):

        self.db = DatabaseManager()

        self.pdf_generator = PDFGenerator()

        self.invoice_generator = InvoiceNumberGenerator(
            self.db
        )

        self.stop_requested = False

    def stop(self):

        self.stop_requested = True

    @staticmethod
    def clean_value(value):

        if value is None:
            return ""

        return str(value).strip()

    @staticmethod
    def normalize_key(key):

        return " ".join(
            str(key).strip().lower().split()
        )

    def normalize_row(self, row):

        return {
            self.normalize_key(key):
            self.clean_value(value)

            for key, value in row.items()
        }

    @staticmethod
    def parse_date(value):

        if not value:
            return None

        formats = [

            "%d/%m/%Y %H:%M:%S",
            "%d/%m/%Y %H:%M",
            "%d/%m/%Y %I:%M %p",
            "%d/%m/%Y",

            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",

            "%d-%m-%Y %H:%M:%S",
            "%d-%m-%Y",
        ]

        for date_format in formats:

            try:

                return datetime.strptime(
                    value,
                    date_format
                )

            except ValueError:

                continue

        raise ValueError(
            f"Unsupported date format: {value}"
        )

    def prepare_data(self, row, settings):

        date_value = row.get("date & time", "")

        date = self.parse_date(date_value)

        amount = row.get("amount", "")

        calculation = {}

        if amount:

            amount = Decimal(
                amount.replace(",", "")
            )

            calculation = GSTCalculator.calculate(
                amount=amount,
                gst_rate=settings.get(
                    "gst_rate", "18"
                ),
                convenience_fee=settings.get(
                    "convenience_fee", "0"
                ),
                gst_inclusive=True,
            )

        data = {

            # Company information
            "gst_number": settings.get(
                "gst_number", ""
            ),

            "support_mobile": settings.get(
                "support_mobile", ""
            ),

            "support_email": settings.get(
                "support_email", ""
            ),

            # Tutor information
            "beneficiary_id": settings.get("beneficiary_id", ""),
            "beneficiary_name": settings.get("beneficiary_name", ""),

            "bank_account": settings.get(
                "bank_account", ""
            ),

            "ifsc_code": settings.get(
                "ifsc_code", ""
            ),

            "pan_number": settings.get(
                "pan_number", ""
            ),

            "utr_number": settings.get("tutor_utr_number", ""),

            # Customer information
            "customer_name": row.get(
                "bene name", ""
            ),

            "customer_phone": row.get(
                "mobile", ""
            ),

            # Invoice information
            "invoice_date": (
                date.strftime("%d/%m/%Y")
                
                if date else ""
            ),

            # Payment information
            "payment_date": (
                date.strftime(
                    "%b %d, %Y %I:%M %p"
                )
                if date else ""
            ),

            "payment_method": settings.get(
                "payment_method", ""
            ),

            "transaction_id": row.get("utr", ""),

            "order_id": row.get("id", ""),

            # Service information
            "service_name": settings.get(
                "service_name", ""
            ),

            "fee_month": (
                date.strftime("%b, %Y")
                if date else ""
            ),

            "service_amount": (
                f"{amount:.2f}"
                if amount != "" else ""
            ),

            # Footer
            "powered_by": settings.get(
                "powered_by", ""
            ),

            **calculation,
        }

        return data

    def process(
        self,
        records,
        output_folder=None,
        progress_callback=None,
    ):

        self.stop_requested = False

        settings = self.db.get_settings()

        base_folder = Path(
            output_folder
            or settings.get("output_folder")
            or "output"
        )

        batch_name = datetime.now().strftime(
            "Batch_%Y%m%d_%H%M%S_%f"
        )

        batch_folder = base_folder / batch_name

        batch_folder.mkdir(
            parents=True,
            exist_ok=False,
        )

        summary = {

            "total": len(records),
            "processed": 0,
            "successful": 0,
            "skipped": 0,
            "failed": 0,
            "stopped": False,
            "output_folder": str(batch_folder),
            "errors": [],
        }

        for index, original_row in enumerate(
            records,
            start=1
        ):

            if self.stop_requested:

                summary["stopped"] = True

                break

            try:

                row = self.normalize_row(
                    original_row
                )

                name = row.get("bene name", "")

                # Skip rows with blank names
                if not name:

                    summary["skipped"] += 1

                else:

                    data = self.prepare_data(
                        row,
                        settings,
                    )

                    invoice_no = (
                        self.invoice_generator.generate()
                    )

                    data["invoice_no"] = invoice_no

                    filename = receipt_filename(
                        name,
                        invoice_no,
                    )

                    output_path = (
                        batch_folder / filename
                    )

                    self.pdf_generator.generate(
                        data=data,
                        output_path=output_path,
                    )

                    summary["successful"] += 1

                    logger.info(
                        "Draft receipt generated: %s",
                        invoice_no,
                    )

            except Exception as error:

                summary["failed"] += 1

                summary["errors"].append({

                    "record": index,
                    "error": str(error),
                })

                logger.error(
                    "Record %s failed: %s",
                    index,
                    error,
                )

            finally:

                summary["processed"] += 1

                if progress_callback:

                    progress_callback(
                        summary.copy()
                    )

        return summary
