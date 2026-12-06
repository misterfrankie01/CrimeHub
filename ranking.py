"""
ranking.py – Strategy pattern for ordering neighbourhoods.

# Pattern: Strategy (Meeting 7 / Chapter 1 of HFDP).
# Each concrete rule implements the same shape (score).
# The board holds one rule and can swap it at runtime.
"""

from abc import ABC, abstractmethod


class RankingRule(ABC):
    """The shape every ranking rule must fill."""

    @abstractmethod
    def score(self, db, neighbourhood):
        """Return a number used for sorting (higher = higher on the board)."""
        pass

    @abstractmethod
    def label(self):
        """Short name shown in the UI."""
        pass


class ByTotal2025(RankingRule):
    """Rank by total incidents in 2025 (all crime types)."""

    def score(self, db, neighbourhood):
        total = 0
        for crime_type in db.crime_types():
            c = db.count_for(neighbourhood, crime_type, 2025)
            if c is not None:
                total += c
        return total

    def label(self):
        return "Total incidents (2025)"


class ByPersonOffences2025(RankingRule):
    """Rank by 'Offences against a person' in 2025 only."""

    def score(self, db, neighbourhood):
        c = db.count_for(neighbourhood, "Offences against a person", 2025)
        return c if c is not None else 0

    def label(self):
        return "Offences against a person (2025)"


class ByTheftFromCars2025(RankingRule):
    """Rank by 'Theft from cars' in 2025 only."""

    def score(self, db, neighbourhood):
        c = db.count_for(neighbourhood, "Theft from cars", 2025)
        return c if c is not None else 0

    def label(self):
        return "Theft from cars (2025)"


# Convenience registry the controller can use
RULES = {
    "total": ByTotal2025(),
    "person": ByPersonOffences2025(),
    "theft": ByTheftFromCars2025(),
}