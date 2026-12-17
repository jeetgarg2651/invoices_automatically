from pathlib import Path

import pymupdf


BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_PATH = (
    BASE_DIR / "templates" / "receipt_template.pdf"
)


def inspect_pdf(file_path):

    if not file_path.exists():
        raise FileNotFoundError(
            f"Template not found: {file_path}"
        )

    with pymupdf.open(file_path) as document:

        print("=" * 65)
        print("PDF TEMPLATE INSPECTION")
        print("=" * 65)

        print(f"File: {file_path.name}")
        print(f"Total Pages: {len(document)}")

        for index, page in enumerate(document):

            print(f"\nPage: {index + 1}")
            print(f"Width: {page.rect.width}")
            print(f"Height: {page.rect.height}")

            print("\nTEXT COORDINATES")
            print("-" * 65)

            blocks = page.get_text("dict")["blocks"]

            for block in blocks:

                if block["type"] != 0:
                    continue

                for line in block["lines"]:

                    for span in line["spans"]:

                        text = span["text"].strip()

                        if not text:
                            continue

                        x0, y0, x1, y1 = span["bbox"]

                        print(
                            f"Text: {text}\n"
                            f"X: {x0:.2f}, Y: {y0:.2f}\n"
                            f"Right: {x1:.2f}, Bottom: {y1:.2f}\n"
                            f"Font: {span['font']}\n"
                            f"Size: {span['size']:.2f}\n"
                            f"Color: #{span['color']:06X}\n"
                        )


if __name__ == "__main__":

    inspect_pdf(TEMPLATE_PATH)
