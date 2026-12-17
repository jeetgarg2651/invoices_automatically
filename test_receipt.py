
from pathlib import Path
from datetime import datetime

from database.db_manager import DatabaseManager
from core.pdf_generator import PDFGenerator
from core.gst_calculator import GSTCalculator


db = DatabaseManager()

settings = db.get_settings()

amount = "90000"

calculation = GSTCalculator.calculate(
    amount=amount,
    gst_rate=settings.get("gst_rate", "18"),
    convenience_fee=settings.get(
        "convenience_fee", "0"
    ),
    gst_inclusive=True,
)

now = datetime.now()

data = {

    # Static data from SQLite
    "gst_number": settings.get("gst_number", ""),
    "support_mobile": settings.get("support_mobile", ""),
    "support_email": settings.get("support_email", ""),
    "bank_account": settings.get("bank_account", ""),
    "ifsc_code": settings.get("ifsc_code", ""),
    "pan_number": settings.get("pan_number", ""),
    "payment_method": settings.get("payment_method", ""),
    "service_name": settings.get("service_name", ""),
    "powered_by": settings.get("powered_by", ""),

    # Dummy data for layout testing only
    "invoice_no": "TEST",
    "invoice_date": now.strftime("%d/%m/%Y"),

    "beneficiary_id": "DEMO-ID",
    "beneficiary_name": "TEST BENEFICIARY",
    "utr_number": "DEMO-UTR",

    "customer_name": "TEST CUSTOMER",
    "customer_phone": "XXXXXXXXXX",

    "payment_date": now.strftime(
        "%b %d, %Y %I:%M %p"
    ),

    "transaction_id": "DEMO-TXN",
    "order_id": "DEMO-ORDER",

    "fee_month": now.strftime("%b, %Y"),

    "service_amount": amount,

    **calculation,
}

generator = PDFGenerator()

output = Path("output") / (
    f"test_receipt_{now:%Y%m%d_%H%M%S_%f}.pdf"
)

result = generator.generate(
    data=data,
    output_path=output,
)

print("=" * 50)
print("TEST RECEIPT GENERATED")
print("=" * 50)

print(f"PDF: {result.resolve()}")

for key, value in calculation.items():

    print(f"{key}: {value}")
