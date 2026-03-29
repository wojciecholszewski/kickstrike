import csv
import random
from collections import Counter
from datetime import date
from pathlib import Path
from dataclasses import dataclass

DATA_PATH = Path(__file__).parent / "kickstarter_projects.csv"


@dataclass
class Project:
    id: str
    name: str
    category: str
    subcategory: str
    country: str
    goal: float
    pledged: float
    backers: int
    state: str  # "Successful" or "Failed"
    days: int  # campaign duration

    @property
    def multiplier(self) -> float:
        if self.goal <= 0:
            return 0.0
        return self.pledged / self.goal

    @property
    def funded_pct(self) -> float:
        if self.goal <= 0:
            return 0.0
        return (self.pledged / self.goal) * 100

    @property
    def is_success(self) -> bool:
        return self.state == "Successful"


def load_projects(min_goal: float = 100, max_goal: float = 500_000) -> list[Project]:
    projects = []
    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            state = row["State"]
            if state not in ("Successful", "Failed"):
                continue
            goal = float(row["Goal"])
            if goal < min_goal or goal > max_goal:
                continue
            pledged = float(row["Pledged"])

            launched = row["Launched"].split(" ")[0]
            deadline = row["Deadline"]
            try:
                l = date.fromisoformat(launched)
                d = date.fromisoformat(deadline)
                days = (d - l).days
            except ValueError:
                days = 30

            projects.append(Project(
                id=row["ID"],
                name=row["Name"].strip(),
                category=row["Category"],
                subcategory=row["Subcategory"],
                country=row["Country"],
                goal=goal,
                pledged=pledged,
                backers=int(row["Backers"]),
                state=state,
                days=max(1, days),
            ))
    return projects


CATEGORY_SUCCESS_RATES: dict[str, float] = {}


def _compute_category_rates(projects: list[Project]) -> None:
    total: Counter[str] = Counter()
    success: Counter[str] = Counter()
    for p in projects:
        total[p.category] += 1
        if p.is_success:
            success[p.category] += 1
    for cat in total:
        CATEGORY_SUCCESS_RATES[cat] = success[cat] / total[cat] if total[cat] > 0 else 0.0


def draw_projects(pool: list[Project], count: int = 3) -> list[Project]:
    return random.sample(pool, min(count, len(pool)))


def init() -> list[Project]:
    projects = load_projects()
    _compute_category_rates(projects)
    return projects
