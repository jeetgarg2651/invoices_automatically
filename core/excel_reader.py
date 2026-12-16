
from pathlib import Path
from datetime import datetime, date

import openpyxl
import xlrd


class ExcelReader:

    SUPPORTED_EXTENSIONS = {".xlsx", ".xls"}

    def __init__(self, file_path):

        self.file_path = Path(file_path)

    @staticmethod
    def clean_value(value):

        if value is None:
            return ""

        if isinstance(value, datetime):
            return value.strftime("%d/%m/%Y %H:%M:%S")

        if isinstance(value, date):
            return value.strftime("%d/%m/%Y")

        if isinstance(value, float):
            if value.is_integer():
                return str(int(value))

        return str(value).strip()

    def read(self):

        if not self.file_path.exists():
            raise FileNotFoundError("Excel file not found.")

        extension = self.file_path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError("Unsupported Excel file format.")

        if extension == ".xlsx":
            return self.read_xlsx()

        return self.read_xls()

    def read_xlsx(self):

        workbook = openpyxl.load_workbook(
            self.file_path,
            read_only=True,
            data_only=True
        )

        try:

            sheet = workbook.active

            rows = sheet.iter_rows(values_only=True)

            raw_headers = next(rows, None)

            if raw_headers is None:
                raise ValueError("Excel sheet is empty.")

            headers = [
                self.clean_value(value) or f"Column {index + 1}"
                for index, value in enumerate(raw_headers)
            ]

            records = []

            for row in rows:

                cleaned_row = [
                    self.clean_value(value)
                    for value in row
                ]

                # Skip only completely empty rows
                if not any(value != "" for value in cleaned_row):
                    continue

                records.append(cleaned_row)

            return headers, records

        finally:

            workbook.close()

    def read_xls(self):

        workbook = xlrd.open_workbook(
            str(self.file_path)
        )

        try:

            sheet = workbook.sheet_by_index(0)

            if sheet.nrows == 0:
                raise ValueError("Excel sheet is empty.")

            headers = [
                self.clean_value(value) or f"Column {index + 1}"
                for index, value in enumerate(
                    sheet.row_values(0)
                )
            ]

            records = []

            for row_index in range(1, sheet.nrows):

                cleaned_row = []

                for cell in sheet.row(row_index):

                    value = cell.value

                    if cell.ctype == xlrd.XL_CELL_DATE:

                        value = xlrd.xldate_as_datetime(
                            value,
                            workbook.datemode
                        )

                    elif cell.ctype in (
                        xlrd.XL_CELL_EMPTY,
                        xlrd.XL_CELL_BLANK
                    ):

                        value = ""

                    cleaned_row.append(
                        self.clean_value(value)
                    )

                if not any(value != "" for value in cleaned_row):
                    continue

                records.append(cleaned_row)

            return headers, records

        finally:

            workbook.release_resources()
