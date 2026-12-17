
import secrets

from contextlib import closing
from database.db_manager import DatabaseManager


class InvoiceNumberGenerator:

    def __init__(self, db=None):

        self.db = db or DatabaseManager()

    def generate(self):

        with closing(self.db.connect()) as conn:

            try:

                # Prevent simultaneous number allocation
                conn.execute("BEGIN IMMEDIATE")

                digits = 4

                while True:

                    minimum = 10 ** (digits - 1)
                    maximum = (10 ** digits) - 1

                    rows = conn.execute("""
                        SELECT invoice_no
                        FROM invoice_numbers
                        WHERE invoice_no BETWEEN ? AND ?
                    """, (minimum, maximum)).fetchall()

                    used_numbers = {
                        row["invoice_no"]
                        for row in rows
                    }

                    capacity = maximum - minimum + 1

                    # Move to next digit range when exhausted
                    if len(used_numbers) >= capacity:

                        digits += 1
                        continue

                    # Random selection from available numbers
                    available_numbers = [
                        number
                        for number in range(minimum, maximum + 1)
                        if number not in used_numbers
                    ]

                    invoice_no = secrets.choice(
                        available_numbers
                    )

                    conn.execute("""
                        INSERT INTO invoice_numbers (invoice_no)
                        VALUES (?)
                    """, (invoice_no,))

                    conn.commit()

                    return invoice_no

            except Exception:

                conn.rollback()
                raise
