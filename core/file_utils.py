import re


def safe_filename(name):

    name = str(name or "").strip()

    # Remove invalid Windows filename characters
    name = re.sub(
        r'[<>:"/\\|?*\x00-\x1f]',
        "",
        name
    )

    # Replace spaces with underscore
    name = re.sub(r"\s+", "_", name)

    name = name.strip(" ._")

    # Limit filename length
    name = name[:100]

    return name or "Unnamed"


def receipt_filename(name, invoice_no):

    name = safe_filename(name)

    return f"{name}_{invoice_no}.pdf"
