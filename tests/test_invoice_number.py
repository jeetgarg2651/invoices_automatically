
import sqlite3

from core.invoice_number import InvoiceNumberGenerator


class TemporaryDatabase:

    def __init__(self, path):

        self.path = path

        conn = self.connect()

        conn.execute("""
            CREATE TABLE invoice_numbers (
                invoice_no INTEGER PRIMARY KEY,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def connect(self):

        conn = sqlite3.connect(
            self.path,
            timeout=10
        )

        conn.row_factory = sqlite3.Row

        return conn


def test_unique_invoice_numbers(tmp_path):

    db = TemporaryDatabase(
        tmp_path / "test_receipts.db"
    )

    generator = InvoiceNumberGenerator(db)

    numbers = [
        generator.generate()
        for _ in range(100)
    ]

    assert len(numbers) == 100
    assert len(set(numbers)) == 100

    assert all(
        1000 <= number <= 9999
        for number in numbers
    )


def test_number_persistence(tmp_path):

    db = TemporaryDatabase(
        tmp_path / "test_receipts.db"
    )

    generator1 = InvoiceNumberGenerator(db)
    first = generator1.generate()

    generator2 = InvoiceNumberGenerator(db)
    second = generator2.generate()

    assert first != second


def test_range_exhaustion(tmp_path):

    db = TemporaryDatabase(
        tmp_path / "test_receipts.db"
    )

    conn = db.connect()

    conn.executemany(
        "INSERT INTO invoice_numbers (invoice_no) VALUES (?)",
        [(number,) for number in range(1000, 10000)]
    )

    conn.commit()
    conn.close()

    generator = InvoiceNumberGenerator(db)

    number = generator.generate()

    assert 10000 <= number <= 99999
