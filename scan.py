"""
PARS scan-capture CLI.

USB barcode scanners act as keyboard wedges: they "type" the UPC and press Enter.
This script reads stdin a line at a time. New UPC -> prompt for product fields.
Known UPC -> show it, offer skip / edit / increment on_hand.

Run: python scan.py
"""

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "inventory.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id              INTEGER PRIMARY KEY,
    upc             TEXT UNIQUE NOT NULL,
    name            TEXT,
    brand           TEXT,
    size            TEXT,
    category        TEXT,
    par_level       REAL,
    on_hand         REAL DEFAULT 0,
    unit_cost_cents INTEGER,
    notes           TEXT,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scan_log (
    id          INTEGER PRIMARY KEY,
    upc         TEXT NOT NULL,
    action      TEXT NOT NULL,
    scanned_at  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_items_category ON items(category);
CREATE INDEX IF NOT EXISTS idx_scan_log_upc   ON scan_log(upc);
"""


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def prompt(label, default=None, required=False):
    """Prompt with optional default. Empty input keeps default (or returns None)."""
    if default not in (None, ""):
        suffix = f" [{default}]"
    elif required:
        suffix = " *"
    else:
        suffix = ""
    while True:
        try:
            val = input(f"  {label}{suffix}: ").strip()
        except EOFError:
            raise KeyboardInterrupt
        if val:
            return val
        if default not in (None, ""):
            return default
        if not required:
            return None
        print("  (required)")


def show_existing(item):
    bits = [
        item["name"] or "(no name)",
        item["brand"] or "-",
        item["size"] or "-",
        item["category"] or "-",
        f"par={item['par_level'] if item['par_level'] is not None else '-'}",
        f"on_hand={item['on_hand']}",
    ]
    print("  " + "  |  ".join(str(b) for b in bits))


def handle_new(conn, upc, now):
    print(f"  NEW item for UPC {upc}")
    name     = prompt("name",     required=True)
    brand    = prompt("brand")
    size     = prompt("size      (e.g. 750ml, 12oz, 1L)")
    category = prompt("category  (vodka, whiskey, mixer, beer, ...)")
    par_raw  = prompt("par_level (target stock count)")
    par_val  = float(par_raw) if par_raw else None
    conn.execute(
        """INSERT INTO items
               (upc, name, brand, size, category, par_level, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (upc, name, brand, size, category, par_val, now, now),
    )
    conn.execute(
        "INSERT INTO scan_log(upc, action, scanned_at) VALUES (?, 'created', ?)",
        (upc, now),
    )
    conn.commit()
    print("  added.\n")


def handle_existing(conn, item, upc, now):
    show_existing(item)
    choice = input("  [Enter] skip / [e] edit / [+] count one more: ").strip().lower()
    if choice == "e":
        name     = prompt("name",     default=item["name"], required=True)
        brand    = prompt("brand",    default=item["brand"])
        size     = prompt("size",     default=item["size"])
        category = prompt("category", default=item["category"])
        par_raw  = prompt("par_level", default=item["par_level"])
        par_val  = float(par_raw) if par_raw not in (None, "") else None
        conn.execute(
            """UPDATE items
                  SET name=?, brand=?, size=?, category=?, par_level=?, updated_at=?
                WHERE upc=?""",
            (name, brand, size, category, par_val, now, upc),
        )
        conn.execute(
            "INSERT INTO scan_log(upc, action, scanned_at) VALUES (?, 'updated', ?)",
            (upc, now),
        )
        conn.commit()
        print("  updated.\n")
    elif choice == "+":
        conn.execute(
            "UPDATE items SET on_hand = COALESCE(on_hand,0) + 1, updated_at=? WHERE upc=?",
            (now, upc),
        )
        conn.execute(
            "INSERT INTO scan_log(upc, action, scanned_at) VALUES (?, 'count', ?)",
            (upc, now),
        )
        conn.commit()
        new_hand = conn.execute(
            "SELECT on_hand FROM items WHERE upc=?", (upc,)
        ).fetchone()["on_hand"]
        print(f"  on_hand now {new_hand}.\n")
    else:
        conn.execute(
            "INSERT INTO scan_log(upc, action, scanned_at) VALUES (?, 'seen', ?)",
            (upc, now),
        )
        conn.commit()
        print("  skipped.\n")


def main():
    conn = init_db()
    n_items = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    print(f"PARS scan-capture. DB: {DB_PATH.name} ({n_items} items). "
          f"Scan a UPC, or type 'q' to quit.\n")

    while True:
        try:
            upc = input("UPC> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nbye")
            break

        if not upc:
            continue
        if upc.lower() in ("q", "quit", "exit"):
            print("bye")
            break

        now = datetime.now().isoformat(timespec="seconds")
        existing = conn.execute(
            "SELECT * FROM items WHERE upc = ?", (upc,)
        ).fetchone()

        try:
            if existing:
                handle_existing(conn, existing, upc, now)
            else:
                handle_new(conn, upc, now)
        except KeyboardInterrupt:
            print("\n  (cancelled, no change)\n")
            continue


if __name__ == "__main__":
    main()
