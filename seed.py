#!/usr/bin/env python3
"""Seed the VersCafe SQLite database with sample Persian cafe data."""

from db import DEFAULT_DB_PATH, Database


def main() -> None:
    db = Database(DEFAULT_DB_PATH)
    db.init_db()
    if db.seed_demo_data():
        print(f"Sample data inserted into {db.db_path}")
    else:
        print(f"Database already contains data ({db.db_path}); skipping seed.")


if __name__ == "__main__":
    main()
