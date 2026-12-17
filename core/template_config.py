
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_PATH = (
    BASE_DIR / "templates" / "receipt_template.pdf"
)

PAGE_WIDTH = 595.50
PAGE_HEIGHT = 842.25

BLACK = (0.07, 0.07, 0.07)
WHITE = (1, 1, 1)


def field(x, y, width, size=10,
          color=BLACK, bold=False,
          align="left"):

    return {
        "x": x,
        "y": y,
        "width": width,
        "size": size,
        "color": color,
        "font": "hebo" if bold else "helv",
        "align": align,
    }


FIELDS = {

    # Company information
    "gst_number": field(
        35, 113, 190, 9,
        align="right"
    ),

    "support_mobile": field(
        35, 129, 190, 9,
        align="right"
    ),

    "support_email": field(
        35, 144, 190, 9,
        align="right"
    ),

    # Invoice information
    "invoice_no": field(
        100, 176.02, 85, 9, WHITE, True
    ),

    "invoice_date": field(
        254, 176.02, 65, 9, WHITE
    ),

    # Tutor information
    "beneficiary_id": field(
        112, 216.53, 133
    ),

    "beneficiary_name": field(
        135, 227.52, 110
    ),

    "bank_account": field(
        105, 238.45, 140
    ),

    "ifsc_code": field(
        94, 249.38, 151
    ),

    "pan_number": field(
        107, 260.31, 138
    ),

    "utr_number": field(
        109, 270.29, 136
    ),

    # Customer information
    "customer_name": field(
        252.06, 241.65, 155, 10
    ),

    "customer_phone": field(
        296, 255, 111, 10
    ),

    # Payment information
    "payment_date": field(
        415.12, 241.68, 166
    ),

    "payment_method": field(
        514, 255.84, 67
    ),

    "transaction_id": field(
        497, 270.32, 84
    ),

    "order_id": field(
        468, 284.80, 113
    ),

    # Service information
    "service_name": field(
        52.78, 383.81, 320, 12, bold=True
    ),

    "fee_month": field(
        131, 397.88, 220, 12
    ),

    "service_amount": field(
        420, 397.88, 122, 12,
        align="center"
    ),

    # Amount calculation
    "subtotal": field(
        420, 562.01, 122, 11.76,
        align="center"
    ),

    "convenience_fee": field(
        420, 579.92, 122, 11.76,
        align="center"
    ),

    "gst_amount": field(
        420, 597.82, 122, 11.76,
        align="center"
    ),

    "total": field(
        421, 643, 128, 23, WHITE,
        True, "center"
    ),

    # Footer
    "powered_by": field(
        130, 791.96, 220, 11.76, WHITE
    ),
}
