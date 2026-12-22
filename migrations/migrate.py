#!/usr/bin/env python
"""Simple migration runner (Flyway-style).

Applies *.sql files from migrations/<service>/ in lexicographic order and
records them in a schema_migrations table. Safe to re-run: already-applied
migrations are skipped.
"""
import os
import re
import sqlite3
import sys
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).parent


def apply_migrations(db_path: str, service: str) -> None:
    service_dir = MIGRATIONS_DIR / service
    if not service_dir.exists():
        raise SystemExit(f"Migrations directory not found: {service_dir}")

    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version TEXT PRIMARY KEY,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    applied = {row[0] for row in conn.execute("SELECT version FROM schema_migrations")}
    files = sorted(service_dir.glob("V*.sql"))

    for sql_file in files:
        version = sql_file.stem
        if version in applied:
            print(f"Skipping already-applied {version}")
            continue
        print(f"Applying {version}...")
        conn.executescript(sql_file.read_text(encoding="utf-8"))
        conn.execute("INSERT INTO schema_migrations (version) VALUES (?)", (version,))
        conn.commit()
        print(f"Applied {version}")

    conn.close()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python migrate.py <service> <db_path>")
    apply_migrations(sys.argv[2], sys.argv[1])
