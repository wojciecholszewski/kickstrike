"""Game state. One decision per round, resolved immediately."""

from __future__ import annotations

from dataclasses import dataclass, field

from data import MIN_ODDS, Project, Stats, draw_offers

STARTING_CAPITAL = 1_000.0
MIN_STAKE = 10.0
DEFAULT_STAKE_PCT = 0.20

# Running costs, scaled so a whole game costs about 15% of the starting capital
# whatever its length. Sitting out every round is therefore a losing strategy,
# but a long game is no more punishing than a short one.
UPKEEP = {10: 15.0, 20: 8.0, 50: 3.0}

# Endless runs have no fixed length to scale against, so costs are a slice of
# capital instead, and the odds tighten as the market saturates. Without the
# tightening there is never a reason to stop: a flat market compounds, so the
# scoreboard would rank patience rather than judgement.
ENDLESS = 0
ENDLESS_UPKEEP_PCT = 0.005
TIGHTENING_PER_ROUND = 0.001
MIN_MARKET = 0.55


@dataclass
class Result:
    project: Project
    stake: float
    odds: float
    returned: float

    @property
    def profit(self) -> float:
        return self.returned - self.stake

    @property
    def won(self) -> bool:
        return self.project.funded


@dataclass
class Game:
    projects: list[Project]
    stats: Stats
    total_rounds: int
    capital: float = STARTING_CAPITAL
    round: int = 1
    passed: int = 0
    upkeep_paid: float = 0.0
    cashed_out: bool = False
    peak_capital: float = STARTING_CAPITAL
    history: list[Result] = field(default_factory=list)

    @property
    def endless(self) -> bool:
        return self.total_rounds == ENDLESS

    @property
    def upkeep(self) -> float:
        if self.endless:
            return round(self.capital * ENDLESS_UPKEEP_PCT, 2)
        return UPKEEP.get(self.total_rounds, 8.0)

    @property
    def market(self) -> float:
        """Odds multiplier. Endless saturates; fixed-length runs never do."""
        if not self.endless:
            return 1.0
        return max(MIN_MARKET, 1.0 - (self.round - 1) * TIGHTENING_PER_ROUND)

    def odds(self, project: Project) -> float:
        """Payout on this project right now, after any market saturation."""
        return max(MIN_ODDS, round(self.stats.odds(project) * self.market, 2))

    @property
    def rounds_played(self) -> int:
        return self.round - 1

    @property
    def over(self) -> bool:
        if self.bankrupt or self.cashed_out:
            return True
        return not self.endless and self.round > self.total_rounds

    @property
    def bankrupt(self) -> bool:
        return self.capital < MIN_STAKE

    @property
    def roi(self) -> float:
        return (self.capital - STARTING_CAPITAL) / STARTING_CAPITAL * 100

    def offers(self) -> list[Project]:
        return draw_offers(self.projects)

    def best_offer(self, offers: list[Project]) -> Project:
        """The offer whose odds most outrun its real chances."""
        return max(offers, key=self.stats.value)

    def pay_upkeep(self) -> float:
        charge = min(self.upkeep, self.capital)
        self.capital -= charge
        self.upkeep_paid += charge
        return charge

    def default_stake(self) -> float:
        return max(MIN_STAKE, round(self.capital * DEFAULT_STAKE_PCT))

    def back(self, project: Project, stake: float) -> Result:
        stake = min(max(stake, MIN_STAKE), self.capital)
        odds = self.odds(project)
        returned = stake * odds if project.funded else 0.0
        self.capital += returned - stake
        self.peak_capital = max(self.peak_capital, self.capital)
        result = Result(project, stake, odds, returned)
        self.history.append(result)
        return result

    def skip(self) -> None:
        self.passed += 1

    def cash_out(self) -> None:
        """Walk away with what you have. Endless only — the point of the mode."""
        self.cashed_out = True

    def rank(self) -> tuple[str, str]:
        if self.bankrupt:
            return "💀", "Wiped Out"
        roi = self.roi
        if roi < 0:
            return "📉", "Down on the Year"
        if roi < 25:
            return "🌱", "Breaking Even"
        if roi < 100:
            return "🚀", "Sharp Eye"
        if roi < 300:
            return "💰", "Angel Investor"
        if roi < 1000:
            return "🏆", "Fund Manager"
        return "🦄", "Unicorn Hunter"

    def scorecard(self) -> list[tuple[str, int, int, float]]:
        """Per-category record: (category, backed, funded, your hit rate)."""
        rows: dict[str, list[int]] = {}
        for r in self.history:
            row = rows.setdefault(r.project.category, [0, 0])
            row[0] += 1
            row[1] += r.won
        return sorted(
            ((cat, n, hits, hits / n) for cat, (n, hits) in rows.items()),
            key=lambda row: (-row[1], row[0]),
        )
