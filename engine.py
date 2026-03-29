import random
from dataclasses import dataclass, field
from data import Project, draw_projects, CATEGORY_SUCCESS_RATES


@dataclass
class ActiveProject:
    project: Project
    investment: float
    investment_pct: int  # 10-30%
    rounds_left: int
    bonus_multiplier: float = 1.0


@dataclass
class ResolveTwist:
    name: str
    emoji: str
    multiplier: float


@dataclass
class CompletedProject:
    project: Project
    investment: float
    profit: float
    twist: ResolveTwist | None = None


@dataclass
class Event:
    name: str
    emoji: str
    effect: str  # "wallet", "active_bonus", "active_penalty", "info"
    value: float


# ── Resolve twists ───────────────────────────────────────────────────

TWISTS_SUCCESS = [
    ResolveTwist("Viral TikTok", "📱", 1.5),
    ResolveTwist("Donor Match", "🤝", 2.0),
    ResolveTwist("Media Buzz", "📰", 1.3),
    ResolveTwist("Celebrity Endorsement", "⭐", 1.8),
    ResolveTwist("Problemy z produkcją", "🏭", 0.5),
    ResolveTwist("Opóźnienie w dostawie", "🚚", 0.7),
    ResolveTwist("Zwroty od backerów", "↩️", 0.6),
]

TWISTS_FAIL = [
    ResolveTwist("Partial Refund", "💸", 0.3),
    ResolveTwist("Salvage Deal", "🔧", 0.4),
]

# ── Random events ────────────────────────────────────────────────────

EVENTS_POSITIVE = [
    Event("Artykuł w TechCrunch", "📰", "active_bonus", 1.3),
    Event("Strona główna KS", "🏠", "active_bonus", 1.5),
    Event("Anioł biznesu", "👼", "wallet", 0.15),
    Event("Wygrana w konkursie", "🏅", "wallet", 0.10),
    Event("Darmowy marketing", "📣", "active_bonus", 1.2),
]

EVENTS_NEGATIVE = [
    Event("Zepsuty laptop", "💻", "wallet", -0.08),
    Event("Prowizja KS", "💳", "active_penalty", 0.8),
    Event("Konkurent", "⚔️", "active_penalty", 0.7),
    Event("Problemy z dostawcą", "📦", "active_penalty", 0.75),
    Event("Podatki", "🏛️", "wallet", -0.05),
]

EVENTS_NEUTRAL = [
    Event("Insider Tip", "🕵️", "info", 0),
]


@dataclass
class GameState:
    wallet: float
    total_rounds: int
    current_round: int = 1
    active_projects: list[ActiveProject] = field(default_factory=list)
    completed: list[CompletedProject] = field(default_factory=list)
    skipped_rounds: int = 0
    starting_wallet: float = 0.0
    hot_category: str | None = None
    events_log: list[Event] = field(default_factory=list)

    @property
    def is_game_over(self) -> bool:
        return self.current_round > self.total_rounds


class GameEngine:
    def __init__(self, pool: list[Project], wallet: float, total_rounds: int):
        self.pool = list(pool)
        self.state = GameState(
            wallet=wallet,
            total_rounds=total_rounds,
            starting_wallet=wallet,
        )
        self._used_ids: set[str] = set()
        self._all_categories = list(CATEGORY_SUCCESS_RATES.keys())
        self._hot_rounds_left = 0

    def _rotate_hot_category(self):
        if self._all_categories:
            self.state.hot_category = random.choice(self._all_categories)
            self._hot_rounds_left = 2

    def get_offers(self, count: int = 3) -> list[Project]:
        available = [p for p in self.pool if p.id not in self._used_ids]
        affordable = [p for p in available if p.goal * 0.10 <= self.state.wallet]
        if len(affordable) < count:
            affordable = sorted(available, key=lambda p: p.goal)[:max(count * 10, 100)]

        # ~25% of rounds: force all-fail offers
        if random.random() < 0.25:
            failed_pool = [p for p in affordable if not p.is_success]
            if len(failed_pool) >= count:
                return random.sample(failed_pool, count)

        return draw_projects(affordable, count)

    def launch_project(self, project: Project, invest_pct: int) -> ActiveProject:
        invest_pct = max(10, min(30, invest_pct))
        investment = project.goal * (invest_pct / 100)

        if investment > self.state.wallet:
            raise ValueError(f"Need ${investment:,.0f}, have ${self.state.wallet:,.0f}")

        self.state.wallet -= investment
        self._used_ids.add(project.id)

        if project.days <= 30:
            delay = 1
        elif project.days <= 60:
            delay = 2
        else:
            delay = 3

        active = ActiveProject(
            project=project,
            investment=investment,
            investment_pct=invest_pct,
            rounds_left=delay,
        )
        self.state.active_projects.append(active)
        return active

    def skip_round(self) -> None:
        self.state.skipped_rounds += 1

    def advance_round(self) -> tuple[list[CompletedProject], Event | None]:
        resolved = []
        still_active = []

        for active in self.state.active_projects:
            active.rounds_left -= 1
            if active.rounds_left <= 0:
                completed = self._resolve_project(active)
                resolved.append(completed)
                self.state.completed.append(completed)
            else:
                still_active.append(active)

        self.state.active_projects = still_active

        # Random event (~20% chance per round)
        event = self._maybe_random_event()

        # Hot category: appears every 5 rounds, lasts 2 rounds
        if self._hot_rounds_left > 0:
            self._hot_rounds_left -= 1
            if self._hot_rounds_left == 0:
                self.state.hot_category = None
        if self.state.current_round % 5 == 0:
            self._rotate_hot_category()

        self.state.current_round += 1
        return resolved, event

    def _maybe_random_event(self) -> Event | None:
        if random.random() >= 0.20:
            return None

        # 40% positive, 40% negative, 20% neutral
        roll = random.random()
        if roll < 0.40:
            event = random.choice(EVENTS_POSITIVE)
        elif roll < 0.80:
            event = random.choice(EVENTS_NEGATIVE)
        else:
            event = random.choice(EVENTS_NEUTRAL)

        self.state.events_log.append(event)
        self._apply_event(event)
        return event

    def _apply_event(self, event: Event):
        if event.effect == "wallet":
            change = self.state.wallet * abs(event.value)
            if event.value > 0:
                self.state.wallet += change
            else:
                self.state.wallet = max(0, self.state.wallet - change)

        elif event.effect in ("active_bonus", "active_penalty"):
            for a in self.state.active_projects:
                a.bonus_multiplier *= event.value

    def _resolve_project(self, active: ActiveProject) -> CompletedProject:
        p = active.project
        twist = None

        if p.is_success:
            surplus = p.pledged - p.goal

            # Kickstarter platform fee: 8% of pledged
            platform_fee = p.pledged * 0.08
            surplus = max(0, surplus - platform_fee)

            # Share multiplier: 10%→0.5x, 20%→1x, 30%→1.5x
            share_multiplier = active.investment_pct / 20
            earnings = surplus * share_multiplier

            # Event bonuses accumulated on this project
            earnings *= active.bonus_multiplier

            # Hot category bonus
            if self.state.hot_category and p.category == self.state.hot_category:
                earnings *= 1.25

            # 25% chance of twist
            if random.random() < 0.25:
                twist = random.choice(TWISTS_SUCCESS)
                earnings *= twist.multiplier

            self.state.wallet += active.investment + earnings
            net = earnings
        else:
            net = -active.investment

            # 15% chance of a fail twist (partial recovery)
            if random.random() < 0.15:
                twist = random.choice(TWISTS_FAIL)
                recovered = active.investment * twist.multiplier
                self.state.wallet += recovered
                net = -(active.investment - recovered)

        return CompletedProject(
            project=p,
            investment=active.investment,
            profit=net,
            twist=twist,
        )

    def force_resolve_remaining(self) -> list[CompletedProject]:
        resolved = []
        for active in self.state.active_projects:
            completed = self._resolve_project(active)
            resolved.append(completed)
            self.state.completed.append(completed)
        self.state.active_projects = []
        return resolved

    def get_rank(self) -> tuple[str, str]:
        s = self.state
        if s.wallet <= 0:
            return "💀", "Bankrupt"
        roi = ((s.wallet - s.starting_wallet) / s.starting_wallet) * 100
        if roi < 0:
            return "📉", "Failed Entrepreneur"
        if roi < 50:
            return "🌱", "Hobby Entrepreneur"
        if roi < 200:
            return "🚀", "Startup Founder"
        if roi < 1000:
            return "💰", "Angel Investor"
        if roi < 5000:
            return "🏆", "Venture Capitalist"
        return "🦄", "Unicorn Hunter"
