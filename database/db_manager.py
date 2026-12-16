
import os
import sqlite3

from pathlib import Path
from contextlib import closing


APP_DIR = Path(
    os.getenv("LOCALAPPDATA") or Path.home()
) / "BulkReceiptGenerator"

APP_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = APP_DIR / "receipts.db"


DEFAULT_SETTINGS = {
    "company_name": "FeeFlex",
    "gst_number": "24AAJCN5536E1ZJ",
    "support_mobile": "+91 7567574758",
    "support_email": "support@feeflex.in",
    "service_name": "Tuition Fee",
    "gst_rate": "18",
    "convenience_fee": "0",
    "payment_method": "Credit Card",
    "powered_by": "Nexasoft Technologies Pvt Ltd",
    "output_folder": str(
        Path.home() / "Documents" / "Receipts"
    ),
}


class DatabaseManager:

    def __init__(self):

        self.db_path = DB_PATH
        self.initialize_database()

    def connect(self):

        connection = sqlite3.connect(
            str(self.db_path),
            timeout=10
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize_database(self):

        with closing(self.connect()) as conn:

            with conn:

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS settings (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS generation_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        excel_filename TEXT NOT NULL,
                        total_records INTEGER DEFAULT 0,
                        successful INTEGER DEFAULT 0,
                        failed INTEGER DEFAULT 0,
                        output_folder TEXT,
                        status TEXT,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS invoice_counter (
                        id INTEGER PRIMARY KEY CHECK (id = 1),
                        next_invoice_no INTEGER NOT NULL
                    )
                """)

                conn.executemany("""
                    INSERT OR IGNORE INTO settings (key, value)
                    VALUES (?, ?)
                """, DEFAULT_SETTINGS.items())

    def get_settings(self):

        with closing(self.connect()) as conn:

            rows = conn.execute("""
                SELECT key, value FROM settings
            """).fetchall()

            return {
                row["key"]: row["value"]
                for row in rows
            }

    def get_setting(self, key, default=""):

        with closing(self.connect()) as conn:

            row = conn.execute("""
                SELECT value FROM settings
                WHERE key = ?
            """, (key,)).fetchone()

            return row["value"] if row else default

    def save_settings(self, settings):

        with closing(self.connect()) as conn:

            with conn:

                conn.executemany("""
                    INSERT INTO settings (key, value)
                    VALUES (?, ?)
                    ON CONFLICT(key)
                    DO UPDATE SET value = excluded.value
                """, [
                    (key, str(value))
                    for key, value in settings.items()
                ])
