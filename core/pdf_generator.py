
from pathlib import Path

import pymupdf

from core.template_config import (
    TEMPLATE_PATH,
    FIELDS,
    PAGE_WIDTH,
    PAGE_HEIGHT,
)


class PDFGenerator:

    def __init__(self, template_path=None):

        self.template_path = Path(
            template_path or TEMPLATE_PATH
        )

        if not self.template_path.exists():
            raise FileNotFoundError(
                f"Template not found: {self.template_path}"
            )
            
    def adjust_customer_layout(self, page):

        # Remove existing phone label
        page.add_redact_annot(
            pymupdf.Rect(251, 259, 294, 273),
            fill=None,
        )

        page.apply_redactions(
            images=0,
            graphics=0,
        )

        # Insert phone label at new position
        page.insert_text(
            (252.06, 255),
            "Phone :",
            fontsize=10.13,
            fontname="helv",
            color=(0.07, 0.07, 0.07),
        )

    def insert_field(self, page, field_name, value):

        if value is None:
            return

        value = str(value).strip()

        if not value:
            return

        config = FIELDS[field_name]

        x = config["x"]
        y = config["y"]
        width = config["width"]
        size = config["size"]
        font = config["font"]
        color = config["color"]

        value = " ".join(value.split())

        text_width = pymupdf.get_text_length(
            value,
            fontname=font,
            fontsize=size,
        )

        # Reduce font size for longer values
        if text_width > width:

            size = size * width / text_width

            if size < 6:
                raise ValueError(
                    f"Value too long for field: {field_name}"
                )

        text_width = pymupdf.get_text_length(
            value,
            fontname=font,
            fontsize=size,
        )

        if config["align"] == "right":

            x += width - text_width

        elif config["align"] == "center":

            x += (width - text_width) / 2

        page.insert_text(
            (x, y),
            value,
            fontsize=size,
            fontname=font,
            color=color,
            overlay=True,
        )

    def generate(self, data, output_path):

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if output_path.exists():
            raise FileExistsError(
                f"Output already exists: {output_path}"
            )

        with pymupdf.open(self.template_path) as doc:

            if len(doc) != 1:
                raise ValueError(
                    "Template must contain one page"
                )

            page = doc[0]

            if (
                abs(page.rect.width - PAGE_WIDTH) > 1
                or abs(page.rect.height - PAGE_HEIGHT) > 1
            ):
                raise ValueError(
                    "Template page size does not match"
                )
                
            self.adjust_customer_layout(page)

            for field_name in FIELDS:

                self.insert_field(
                    page,
                    field_name,
                    data.get(field_name, ""),
                )

            # Clearly identify preliminary test output
            page.insert_text(
                (210, 470),
                "DRAFT - NOT VALID",
                fontsize=18,
                fontname="hebo",
                color=(0.75, 0.15, 0.15),
                overlay=True,
            )

            doc.save(
                str(output_path),
                garbage=4,
                deflate=True,
            )

        return output_path
