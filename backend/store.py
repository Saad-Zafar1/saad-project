import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from security import password_hash

ROOT = Path(__file__).resolve().parents[1]


def connect():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "campusbook"),
        user=os.getenv("DB_USER", "campusbook"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
        options="-c statement_timeout=6000 -c lock_timeout=4000",
        row_factory=dict_row,
    )


def initialize():
    with connect() as db:
        db.execute("SELECT pg_advisory_xact_lock(323000)")
        for name in ("schema.sql", "seed.sql"):
            db.execute((ROOT / "database" / name).read_text(encoding="utf-8"))
        for name in ("student", "admin"):
            password = os.environ[f"{name.upper()}_PASSWORD"]
            if len(password) < 12:
                raise ValueError(f"{name.upper()}_PASSWORD must have at least 12 characters")
            # Apply changes in operator-provided passwords on restart.
            db.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (%s,%s,%s) "
                "ON CONFLICT (username) DO UPDATE SET password_hash = EXCLUDED.password_hash",
                (name, password_hash(password), name),
            )


def take_slot_lock(db, day, hour):
    # Namespace 323 selects lock keys reserved for CampusBook hours.
    db.execute("SELECT pg_advisory_xact_lock(%s, %s)", (323, day.toordinal() * 24 + hour))


def read_bookings(db, conditions, params):
    return db.execute(
        "SELECT b.*, u.username, array_agg(i.resource_id ORDER BY i.resource_id) AS resource_ids, "
        "array_agg(r.name ORDER BY i.resource_id) AS resource_names "
        "FROM bookings b JOIN users u ON u.id=b.user_id "
        "JOIN booking_items i ON i.booking_id=b.id JOIN resources r ON r.id=i.resource_id "
        f"WHERE {conditions} GROUP BY b.id, u.username ORDER BY b.id DESC",
        params,
    ).fetchall()


def active_bookings(db, day, hour):
    return read_bookings(db, "b.day=%s AND b.hour=%s AND b.state IN ('confirmed','pending')",
                         (day, hour))


def hold(db, booking, state):
    db.execute("UPDATE bookings SET state=%s WHERE id=%s", (state, booking["id"]))
    for resource in booking["resource_ids"]:
        db.execute(
            "INSERT INTO slot_allocations (day,hour,resource_id,booking_id) VALUES (%s,%s,%s,%s)",
            (booking["day"], booking["hour"], resource, booking["id"]),
        )
