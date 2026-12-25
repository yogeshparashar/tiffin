"""Where orders are kept: PostgreSQL if DATABASE_URL is set, otherwise a SQLite file."""
import os
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path

URL = os.environ.get("DATABASE_URL")
MARK = "%s" if URL else "?"  # how each database writes a gap to be filled in


@contextmanager
def connection():
    if URL:
        import psycopg  # the one dependency, needed only for PostgreSQL
        db = psycopg.connect(URL, connect_timeout=5)
    else:
        db = sqlite3.connect(os.environ.get("SQLITE_FILE", "tiffin.db"))
    try:
        with db:  # commit if all went well, undo if not
            yield db
    finally:
        db.close()


def migrate():
    """Run each file in migrations/ once, in order of name. One statement per file."""
    with connection() as db:
        if URL:
            db.execute("SELECT pg_advisory_xact_lock(1)")  # two copies starting together take turns
        db.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
        done = {name for (name,) in db.execute("SELECT name FROM schema_migrations")}
        for file in sorted(Path(__file__).with_name("migrations").glob("*.sql")):
            if file.name not in done:
                db.execute(file.read_text())
                db.execute(f"INSERT INTO schema_migrations VALUES ({MARK})", (file.name,))


def save_order(dish, boxes):
    order_id = str(uuid.uuid4())
    with connection() as db:
        db.execute(f"INSERT INTO orders (id, dish, boxes) VALUES ({MARK}, {MARK}, {MARK})",
                   (order_id, dish, boxes))
    return order_id


def check():
    with connection() as db:
        db.execute("SELECT 1 FROM orders LIMIT 1")
