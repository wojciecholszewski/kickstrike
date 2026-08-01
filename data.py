"""Loading the Kickstarter dataset and the historical stats the game teaches."""

from __future__ import annotations

import csv
import marshal
import random
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

# sys._MEIPASS is where PyInstaller unpacks the bundled CSV.
_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
DATA_PATH = _ROOT / "kickstarter_projects.csv"
CACHE_PATH = Path.home() / ".kickstrike-cache"
CACHE_VERSION = 2

MIN_GOAL = 100
MAX_GOAL = 500_000

# Goal brackets. The payout odds are derived from these and from nothing else,
# so the odds never leak how good the category, the length, the country or the
# year are — those are the parts the player is meant to work out.
GOAL_EDGES = [0, 500, 1_000, 2_500, 5_000, 10_000, 25_000, 50_000, 100_000]
DAY_EDGES = [0, 20, 30, 45, 60]

HOUSE_EDGE = 0.97  # odds pay 97% of fair value
MIN_ODDS, MAX_ODDS = 1.05, 12.0

# A slice needs this many campaigns before the game will teach a rate from it.
MIN_SAMPLE = 300


@dataclass
class Project:
    # Declared by hand rather than via dataclass(slots=True), which needs 3.10.
    # Worth keeping: the pool holds 326K of these.
    __slots__ = ("name", "category", "subcategory", "country", "goal",
                 "pledged", "backers", "days", "year", "funded")

    name: str
    category: str
    subcategory: str
    country: str
    goal: float
    pledged: float
    backers: int
    days: int
    year: int
    funded: bool

    @property
    def funded_pct(self) -> float:
        return (self.pledged / self.goal) * 100 if self.goal else 0.0


def _bracket(value: float, edges: list[int]) -> int:
    """Index of the bracket `value` falls into; len(edges) means 'above the last edge'."""
    for i, edge in enumerate(edges):
        if value <= edge:
            return i
    return len(edges)


def goal_bracket(goal: float) -> int:
    return _bracket(goal, GOAL_EDGES)


def days_bracket(days: int) -> int:
    return _bracket(days, DAY_EDGES)


def days_bracket_label(i: int) -> str:
    if i == 0:
        return f"under {DAY_EDGES[1]} days"
    if i > len(DAY_EDGES) - 1:
        return f"over {DAY_EDGES[-1]} days"
    return f"{DAY_EDGES[i - 1]}–{DAY_EDGES[i]} days"


def _parse_csv() -> list[tuple]:
    rows = []
    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # header
        for row in reader:
            if row[10] not in ("Successful", "Failed"):
                continue
            goal = float(row[7])
            if not MIN_GOAL <= goal <= MAX_GOAL:
                continue
            try:
                launched = date.fromisoformat(row[5][:10])
                days = (date.fromisoformat(row[6]) - launched).days
            except ValueError:
                launched, days = date(int(row[5][:4]), 1, 1), 30
            rows.append((
                row[1].strip(), row[2], row[3], row[4], goal, float(row[8]),
                int(row[9]), max(1, days), launched.year, row[10] == "Successful",
            ))
    return rows


def load_data() -> tuple[list[Project], "Stats"]:
    """Projects and their stats, from a local cache when the CSV is unchanged."""
    fingerprint = [CACHE_VERSION, DATA_PATH.stat().st_size]
    try:
        cached = marshal.loads(CACHE_PATH.read_bytes())
        if cached["fingerprint"] == fingerprint:
            return ([Project(*row) for row in cached["rows"]],
                    Stats(cached["tables"]))
    except (OSError, ValueError, EOFError, TypeError, KeyError):
        pass

    rows = _parse_csv()
    projects = [Project(*row) for row in rows]
    stats = Stats.compute(projects)
    try:
        CACHE_PATH.write_bytes(marshal.dumps(
            {"fingerprint": fingerprint, "rows": rows, "tables": stats.tables}
        ))
    except OSError:
        pass  # a read-only home is not a reason to refuse to play
    return projects, stats


class Stats:
    """Real success rates, sliced every way the player can see a project."""

    SLICES = {
        "goal": lambda p: goal_bracket(p.goal),
        "days": lambda p: days_bracket(p.days),
        "category": lambda p: p.category,
        "subcategory": lambda p: p.subcategory,
        "country": lambda p: p.country,
        "year": lambda p: p.year,
    }

    def __init__(self, tables: dict):
        self.tables = tables
        self.overall = tables["overall"]
        self.by_goal = tables["goal"]
        self.by_days = tables["days"]
        self.by_category = tables["category"]
        self.by_subcategory = tables["subcategory"]
        self.by_country = tables["country"]
        self.by_year = tables["year"]

    @classmethod
    def compute(cls, projects: list[Project]) -> "Stats":
        tables = {name: cls._rates(projects, key)
                  for name, key in cls.SLICES.items()}
        tables["overall"] = sum(p.funded for p in projects) / len(projects)
        return cls(tables)

    @staticmethod
    def _rates(projects, key) -> dict:
        total: Counter = Counter()
        hits: Counter = Counter()
        for p in projects:
            k = key(p)
            total[k] += 1
            hits[k] += p.funded
        return {k: hits[k] / n for k, n in total.items() if n >= MIN_SAMPLE}

    def odds(self, project: Project) -> float:
        """Payout multiplier on a winning stake. Derived from the goal alone."""
        rate = self.by_goal.get(goal_bracket(project.goal), self.overall)
        return round(min(MAX_ODDS, max(MIN_ODDS, HOUSE_EDGE / rate)), 2)

    def _signals(self, project: Project) -> list[tuple[float, str]]:
        """Every rate the player could have looked up, and what it describes."""
        candidates = [
            (self.by_subcategory.get(project.subcategory),
             f"{project.category} / {project.subcategory} projects"),
            (self.by_category.get(project.category), f"{project.category} projects"),
            (self.by_days.get(days_bracket(project.days)),
             f"campaigns running {days_bracket_label(days_bracket(project.days))}"),
            (self.by_country.get(project.country), f"projects from {project.country}"),
            (self.by_year.get(project.year), f"campaigns launched in {project.year}"),
        ]
        return [(rate, subject) for rate, subject in candidates if rate is not None]

    def estimate(self, project: Project) -> float:
        """Rough odds of funding, combining every visible signal."""
        # Subcategory already contains the category, so only the finer of the
        # two is used — counting both would double up on the same signal.
        rates = [
            self.by_subcategory.get(project.subcategory)
            or self.by_category.get(project.category),
            self.by_days.get(days_bracket(project.days)),
            self.by_country.get(project.country),
            self.by_year.get(project.year),
            self.by_goal.get(goal_bracket(project.goal)),
        ]
        estimate = self.overall
        for rate in rates:
            if rate:
                estimate *= rate / self.overall
        return min(0.95, max(0.02, estimate))

    def value(self, project: Project) -> float:
        """Expected return per $1 staked. Above 1.0 means the odds are too generous."""
        return self.estimate(project) * self.odds(project)

    def lesson(self, project: Project) -> str:
        """The single most informative thing the player could have known."""
        signals = self._signals(project)
        if not signals:
            return ""
        rate, subject = max(signals, key=lambda s: abs(s[0] - self.overall))
        gap = abs(rate - self.overall)
        adverb = "far " if gap > 0.15 else ""
        direction = "above" if rate > self.overall else "below"
        return (f"{subject} get funded {rate * 100:.0f}% of the time — "
                f"{adverb}{direction} the {self.overall * 100:.0f}% average.")


def draw_offers(projects: list[Project], count: int = 3) -> list[Project]:
    """Projects that differ by category, so the choice is worth making.

    Scans one large sample rather than re-rolling, so it finds distinct
    categories whenever the pool holds them, however lopsided the pool is.
    """
    sample = random.sample(projects, min(len(projects), count * 60))
    picks: list[Project] = []
    spares: list[Project] = []
    seen: set[str] = set()
    for project in sample:
        if project.category in seen:
            spares.append(project)
        else:
            picks.append(project)
            seen.add(project.category)
            if len(picks) == count:
                return picks
    # Fewer distinct categories than offers — top up with the leftovers.
    return picks + spares[:count - len(picks)]
