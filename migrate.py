"""
migrate.py – build crimehub.sqlite3 from data/incidents.json
Run once (or whenever the JSON changes):  python migrate.py
"""

from pathlib import Path
import json
import sqlite3

BASE = Path(__file__).resolve().parent
JSON_PATH = BASE / "data" / "incidents.json"
DB_PATH = BASE / "crimehub.sqlite3"

YEARS = list(range(2016, 2026))  # index 0 = 2016 … index 9 = 2025


def build():
    with open(JSON_PATH, encoding="utf-8") as f:
        library = json.load(f)

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE neighbourhood (
            id   INTEGER PRIMARY KEY,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE crime_type (
            id   INTEGER PRIMARY KEY,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE incident (
            neighbourhood_id INTEGER NOT NULL,
            crime_type_id    INTEGER NOT NULL,
            year             INTEGER NOT NULL,
            count            INTEGER,
            PRIMARY KEY (neighbourhood_id, crime_type_id, year),
            FOREIGN KEY (neighbourhood_id) REFERENCES neighbourhood(id),
            FOREIGN KEY (crime_type_id)    REFERENCES crime_type(id)
        );
    """)

    hood_ids = {}
    type_ids = {}

    for hood_name, types in library.items():
        cur.execute("INSERT INTO neighbourhood (name) VALUES (?)", (hood_name,))
        hood_ids[hood_name] = cur.lastrowid

        for type_name, series in types.items():
            if type_name not in type_ids:
                cur.execute("INSERT INTO crime_type (name) VALUES (?)", (type_name,))
                type_ids[type_name] = cur.lastrowid

            for idx, count in enumerate(series):
                year = YEARS[idx]
                cur.execute(
                    """INSERT INTO incident
                       (neighbourhood_id, crime_type_id, year, count)
                       VALUES (?, ?, ?, ?)""",
                    (hood_ids[hood_name], type_ids[type_name], year, count),
                )

    conn.commit()
    conn.close()
    print(f"Built {DB_PATH}")
    print(f"  neighbourhoods: {len(hood_ids)}")
    print(f"  crime types:    {len(type_ids)}")
    print(f"  years:          {YEARS[0]}–{YEARS[-1]}")


if __name__ == "__main__":
    build()