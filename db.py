"""Database connection, initialization, migrations, and demo seeding for VersCafe."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "db.sqlite3"
SCHEMA_PATH = BASE_DIR / "schema.sql"

ORDER_STATUSES: tuple[str, ...] = (
    "در انتظار",
    "در حال آماده‌سازی",
    "تحویل شد",
    "پرداخت شد",
    "لغو شد",
)


class Database:
    """Lightweight SQLite wrapper with foreign keys enabled and safe queries."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def query(
        self,
        sql: str,
        params: Iterable[Any] = (),
        one: bool = False,
    ) -> Any:
        with self.connect() as conn:
            cur = conn.execute(sql, tuple(params))
            rows = cur.fetchall()
            cur.close()
        return (rows[0] if rows else None) if one else rows

    def execute(self, sql: str, params: Iterable[Any] = ()) -> int:
        with self.connect() as conn:
            cur = conn.execute(sql, tuple(params))
            conn.commit()
            return cur.lastrowid or 0

    def has_column(self, table: str, column: str) -> bool:
        cols = self.query(f"PRAGMA table_info({table});")
        return any(r["name"] == column for r in cols)

    def init_db(self) -> None:
        """Create schema and apply additive migrations without wiping existing data."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.db_path.exists():
            self.db_path.touch()

        if SCHEMA_PATH.exists():
            with self.connect() as conn, SCHEMA_PATH.open("r", encoding="utf-8") as fh:
                conn.executescript(fh.read())
                conn.commit()

        if not self.has_column("user", "CreatedAt"):
            self.execute("ALTER TABLE user ADD COLUMN CreatedAt TEXT;")
            self.execute(
                "UPDATE user SET CreatedAt = COALESCE(CreatedAt, datetime('now'));"
            )

        if not self.has_column("menu", "Category"):
            self.execute("ALTER TABLE menu ADD COLUMN Category TEXT DEFAULT 'عمومی';")
        if not self.has_column("menu", "IsAvailable"):
            self.execute("ALTER TABLE menu ADD COLUMN IsAvailable INTEGER DEFAULT 1;")

        if not self.has_column("checkout", "CreatedAt"):
            self.execute("ALTER TABLE checkout ADD COLUMN CreatedAt TEXT;")
            self.execute(
                "UPDATE checkout SET CreatedAt = COALESCE(CreatedAt, datetime('now'));"
            )
        if not self.has_column("checkout", "Status"):
            self.execute(
                "ALTER TABLE checkout ADD COLUMN Status TEXT DEFAULT 'در انتظار';"
            )
        if not self.has_column("checkout", "Notes"):
            self.execute("ALTER TABLE checkout ADD COLUMN Notes TEXT;")

    def seed_demo_data(self) -> bool:
        """Populate realistic Persian cafe demo records if the database is empty."""
        count = self.query("SELECT COUNT(*) AS C FROM menu", one=True)["C"]
        if count > 0:
            return False

        menu_items = [
            ("اسپرسو دبل", 65000, "قهوه گرم", 1),
            ("لته کارامل", 115000, "قهوه گرم", 1),
            ("کاپوچینو کلاسیک", 95000, "قهوه گرم", 1),
            ("آیس آمریکانو", 85000, "نوشیدنی سرد", 1),
            ("موکا سرد", 125000, "نوشیدنی سرد", 1),
            ("چیزکیک سن‌سباستین", 145000, "کیک و دسر", 1),
            ("کروسان شکلاتی", 90000, "کیک و دسر", 0),
        ]
        menu_ids: list[int] = []
        for name, price, category, available in menu_items:
            menu_ids.append(
                self.execute(
                    "INSERT INTO menu(Name, Price, Category, IsAvailable) VALUES (?, ?, ?, ?)",
                    (name, price, category, available),
                )
            )

        customers = [
            ("احسان", "خدادوست", "09123456789"),
            ("سارا", "محمدی", "09129876543"),
            ("علی", "رضایی", "09351122334"),
            ("نگار", "حسینی", "09194455667"),
        ]
        user_ids: list[int] = []
        for first, last, phone in customers:
            user_ids.append(
                self.execute(
                    "INSERT INTO user(FirstName, LastName, Phone, CreatedAt) VALUES (?, ?, ?, datetime('now'))",
                    (first, last, phone),
                )
            )

        orders = [
            (user_ids[0], menu_ids[1], 2, 115000, "پرداخت شد", "بدون شکر، با شیر جو"),
            (user_ids[1], menu_ids[5], 1, 145000, "تحویل شد", "سرو در سالن"),
            (user_ids[2], menu_ids[3], 3, 85000, "در حال آماده‌سازی", "یخ کمتر"),
            (user_ids[3], menu_ids[0], 2, 65000, "در انتظار", "بیرون‌بر"),
            (user_ids[1], menu_ids[4], 1, 125000, "لغو شد", "تغییر سفارش مشتری"),
        ]
        for uid, mid, qty, price, status, notes in orders:
            self.execute(
                """
                INSERT INTO checkout(UserID, quantity, ItemID, ItemPrice, TotalPrice, Status, Notes, CreatedAt)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
                """,
                (uid, qty, mid, price, price * qty, status, notes),
            )

        return True
