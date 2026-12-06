"""
crime_db.py – the single door to the database (Facade pattern).

# Pattern: Facade (Meeting 10 / Milestone 2).
# CrimeDB is the app's one door to the database. All SQL lives here.
# Routes and templates never see a SQL string or a connection.
"""

from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / "crimehub.sqlite3"


class CrimeDB:
    """Facade: every query the webapp needs goes through this class."""

    def __init__(self, path=None):
        self.path = Path(path) if path else DB_PATH

    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def neighbourhoods(self):
        """Return list of all neighbourhood names, sorted."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT name FROM neighbourhood ORDER BY name"
            ).fetchall()
        return [r["name"] for r in rows]

    def crime_types(self):
        """Return list of all crime-type names, sorted."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT name FROM crime_type ORDER BY name"
            ).fetchall()
        return [r["name"] for r in rows]

    def count_for(self, neighbourhood, crime_type, year):
        """Return the count (or None) for one cell."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT i.count
                FROM incident i
                JOIN neighbourhood n ON n.id = i.neighbourhood_id
                JOIN crime_type    t ON t.id = i.crime_type_id
                WHERE n.name = ? AND t.name = ? AND i.year = ?
                """,
                (neighbourhood, crime_type, year),
            ).fetchone()
        return row["count"] if row else None

    def series_for(self, neighbourhood, crime_type):
        """Return the 10-year series (list of counts, may contain None)."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT i.year, i.count
                FROM incident i
                JOIN neighbourhood n ON n.id = i.neighbourhood_id
                JOIN crime_type    t ON t.id = i.crime_type_id
                WHERE n.name = ? AND t.name = ?
                ORDER BY i.year
                """,
                (neighbourhood, crime_type),
            ).fetchall()
        return [r["count"] for r in rows]

    def totals_by_neighbourhood(self, year=2025):
        """Return list of (neighbourhood, total_count) for a year, sorted by total desc."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT n.name AS neighbourhood, SUM(i.count) AS total
                FROM incident i
                JOIN neighbourhood n ON n.id = i.neighbourhood_id
                WHERE i.year = ? AND i.count IS NOT NULL
                GROUP BY n.name
                ORDER BY total DESC
                """,
                (year,),
            ).fetchall()
        return [(r["neighbourhood"], r["total"]) for r in rows]

    def detail_for(self, neighbourhood):
        """Return a dict {crime_type: [c2016 … c2025]} for one neighbourhood."""
        types = self.crime_types()
        result = {}
        for t in types:
            result[t] = self.series_for(neighbourhood, t)
        return result

    def trend(self, series, older_idx=7, newer_idx=9):
        """Gone up / down / same / no data between two year slots. None-safe."""
        if series is None or len(series) <= max(older_idx, newer_idx):
            return "no data"
        older, newer = series[older_idx], series[newer_idx]
        if None in (older, newer):
            return "no data"
        if newer > older:
            return "up"
        if newer < older:
            return "down"
        return "same"