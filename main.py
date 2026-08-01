#!/usr/bin/env python3
"""
KickStrike — back real Kickstarter projects and find out how well you read a market.

Author: Wojciech Olszewski
GitHub: https://github.com/wojciecholszewski
X:      https://x.com/wojols
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

from data import Project, load_data
from game import MIN_STAKE, STARTING_CAPITAL, Game, Result

BOLD, DIM, RESET = "\033[1m", "\033[2m", "\033[0m"
GREEN, RED, YELLOW, CYAN = "\033[32m", "\033[31m", "\033[33m", "\033[36m"
WIDTH = 56
RULE = "─" * WIDTH
SCORE_FILE = Path.home() / ".kickstrike"

TITLE = f"""{BOLD}
  ██╗  ██╗██╗ ██████╗██╗  ██╗
  ██║ ██╔╝██║██╔════╝██║ ██╔╝
  █████╔╝ ██║██║     █████╔╝
  ██╔═██╗ ██║██║     ██╔═██╗
  ██║  ██╗██║╚██████╗██║  ██╗
  ╚═╝  ╚═╝╚═╝ ╚═════╝╚═╝  ╚═╝
  {CYAN}S T R I K E{RESET}
{RESET}"""

HELP = f"""
  {BOLD}HOW TO PLAY{RESET}

  Each round you see three real Kickstarter projects. Back one
  with as much of your capital as you like, or pass.

  If the project got funded, your stake is multiplied by its
  odds. If it did not, you lose the stake. No waiting — you
  find out straight away.

  {BOLD}THE ODDS COME FROM THE GOAL, AND ONLY THE GOAL.{RESET}
  A $90,000 goal pays much more than a $900 goal because most
  big campaigns miss. But four other things on the card also
  decide whether a campaign gets funded, and the odds know
  nothing about any of them:

    subcategory   Tabletop Games 67%, Apps 7%
    length        under 20 days 50%, 46–60 days 28%
    country       United States 42%, Germany 27%
    year          2011 was 51%, 2015 only 32%

  That gap is the game: spot the projects the odds underrate.

  After every round you get a reality check — the real rate you
  could have used — plus which offer was the best value. Learn
  those, and you should be beating the odds by the end.

  Every round costs you a small running fee whether you play or
  not, so sitting out the whole game is not a way to win.

  {BOLD}COMMANDS{RESET}
    A          back A with 20% of your capital
    A 400      back A with $400
    A 25%      back A with 25% of your capital
    S          pass this round
    H          this screen
    Q          quit
"""


def clear() -> None:
    print("\033[2J\033[H", end="")


def money(amount: float) -> str:
    return f"-${abs(amount):,.0f}" if amount < 0 else f"${amount:,.0f}"


def spread(left: str, right: str) -> str:
    """Left text and right text pushed to opposite ends of the box."""
    return f"  {left}{' ' * max(1, WIDTH - len(left) - len(right))}{right}"


def wrapped(text: str) -> str:
    return textwrap.fill(text, WIDTH - 2, initial_indent="  ", subsequent_indent="  ")


def clip(name: str, limit: int) -> str:
    return name[:limit].strip() + ("…" if len(name) > limit else "")


def ask(prompt: str) -> str:
    try:
        return input(f"{BOLD}> {prompt}{RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)


def choose_rounds() -> int:
    print(f"\n{BOLD}  How long a run?{RESET}\n")
    print("  [1] 10 rounds — quick")
    print("  [2] 20 rounds — standard")
    print("  [3] 50 rounds — marathon\n")
    while True:
        choice = ask("(1/2/3): ").lower()
        if choice in ("q", "quit"):
            sys.exit(0)
        if choice in ("1", "2", "3"):
            return (10, 20, 50)[int(choice) - 1]
        print("  1, 2 or 3.")


def show_offers(game: Game, offers: list[Project]) -> None:
    clear()
    print(f"{BOLD}{'═' * (WIDTH + 2)}{RESET}")
    print(BOLD + spread(f"ROUND {game.round}/{game.total_rounds}",
                        f"CAPITAL {money(game.capital)}") + RESET)
    print(f"{BOLD}{'═' * (WIDTH + 2)}{RESET}")
    print(f"{DIM}{spread('', f'running costs −{money(game.upkeep)}')}{RESET}\n")
    for label, p in zip("ABC", offers):
        print(f"  {BOLD}[{label}]{RESET} {CYAN}\"{clip(p.name, 44)}\"{RESET}")
        print(f"      {DIM}{p.category} · {p.subcategory} · {p.country} · {p.year}{RESET}")
        print(f"      Goal {YELLOW}{money(p.goal)}{RESET} · {p.days} days · "
              f"pays {BOLD}×{game.stats.odds(p):.2f}{RESET}")
        print()
    print(f"  {DIM}[S] pass   [H] how to play   [Q] quit{RESET}")
    print(f"  {DIM}enter alone backs A–C with {money(game.default_stake())} "
          f"(20% of capital){RESET}\n")


def show_result(game: Game, result: Result, before: float,
                offers: list[Project]) -> None:
    p = result.project
    print(f"\n  {RULE}")
    if result.won:
        tag = f"{GREEN}FUNDED{RESET}" if p.funded_pct < 500 else f"{YELLOW}RUNAWAY HIT{RESET}"
        print(f"  {tag}  {CYAN}\"{clip(p.name, 38)}\"{RESET}")
        print(f"  Raised {money(p.pledged)} of {money(p.goal)} "
              f"({p.funded_pct:.0f}%) from {p.backers:,} backers\n")
        print(f"  Stake {money(result.stake)} × {result.odds:.2f}  →  "
              f"{GREEN}{money(result.returned)}{RESET}   "
              f"profit {GREEN}+{money(result.profit)}{RESET}")
    else:
        print(f"  {RED}NOT FUNDED{RESET}  {CYAN}\"{clip(p.name, 34)}\"{RESET}")
        print(f"  Raised {money(p.pledged)} of {money(p.goal)} "
              f"({p.funded_pct:.0f}%) from {p.backers:,} backers\n")
        print(f"  Stake {money(result.stake)} lost   "
              f"{RED}{money(result.profit)}{RESET}")
    print(f"  Capital {money(before)} → {BOLD}{money(game.capital)}{RESET}\n")
    print(f"  {BOLD}Reality check{RESET}")
    print(f"{DIM}{wrapped(game.stats.lesson(p))}{RESET}")

    best = game.best_offer(offers)
    if best is p:
        print(f"\n{GREEN}{wrapped('That was the best value on the table.')}{RESET}")
    else:
        label = "ABC"[offers.index(best)]
        advice = (f"Best value was [{label}] {best.subcategory}, about "
                  f"{game.stats.estimate(best) * 100:.0f}% likely "
                  f"at ×{game.stats.odds(best):.2f}.")
        print(f"\n{DIM}{wrapped(advice)}{RESET}")
    print(f"  {RULE}")
    ask("press enter ")


def parse(raw: str, game: Game, offers: list[Project]) -> tuple[int, float] | None:
    """Turn 'B 25%' into (index, stake). None if it is not a bet."""
    tokens = raw.replace(",", " ").split()
    if not tokens:
        return None
    label = tokens[0].upper()
    if label not in "ABC"[:len(offers)] or len(label) != 1:
        return None
    stake = game.default_stake()
    if len(tokens) > 1:
        amount = tokens[1].lstrip("$")
        try:
            stake = (game.capital * float(amount[:-1]) / 100
                     if amount.endswith("%") else float(amount))
        except ValueError:
            return None
    return "ABC".index(label), stake


def play_round(game: Game) -> None:
    offers = game.offers()
    show_offers(game, offers)
    while True:
        raw = ask("")
        command = raw.lower()
        if command in ("q", "quit"):
            sys.exit(0)
        if command == "h":
            clear()
            print(HELP)
            ask("press enter ")
            show_offers(game, offers)
            continue
        if command == "s":
            game.skip()
            return
        bet = parse(raw, game, offers)
        if bet is None:
            print(f"  {DIM}Try: A · A 400 · A 25% · S to pass · H for help{RESET}")
            continue
        index, stake = bet
        if stake < MIN_STAKE:
            print(f"  {RED}Minimum stake is {money(MIN_STAKE)}.{RESET}")
            continue
        if stake > game.capital:
            print(f"  {RED}You have {money(game.capital)}.{RESET}")
            continue
        before = game.capital
        show_result(game, game.back(offers[index], stake), before, offers)
        return


def read_scores() -> dict[str, float]:
    """Best ROI per run length — a 50-round result is not comparable to a 10."""
    try:
        scores = json.loads(SCORE_FILE.read_text())
        return scores if isinstance(scores, dict) else {}
    except (OSError, ValueError):
        return {}


def write_best(rounds: int, roi: float) -> None:
    scores = read_scores()
    scores[str(rounds)] = round(roi, 1)
    try:
        SCORE_FILE.write_text(json.dumps(scores))
    except OSError:
        pass


def show_summary(game: Game) -> None:
    clear()
    icon, rank = game.rank()
    funded = sum(r.won for r in game.history)
    print(f"\n{BOLD}{'═' * (WIDTH + 2)}")
    print("  GAME OVER" + ("  —  WIPED OUT" if game.bankrupt else ""))
    print(f"{'═' * (WIDTH + 2)}{RESET}\n")
    print(f"  Started    {money(STARTING_CAPITAL)}")
    colour = GREEN if game.capital > STARTING_CAPITAL else RED
    print(f"  Finished   {colour}{money(game.capital)}{RESET}")
    print(f"  ROI        {colour}{game.roi:+.0f}%{RESET}\n")
    print(f"  Backed {len(game.history)} projects · {funded} funded · "
          f"passed {game.passed} rounds")
    print(f"  {DIM}Running costs ate {money(game.upkeep_paid)}{RESET}")

    if game.history:
        best = max(game.history, key=lambda r: r.profit)
        worst = min(game.history, key=lambda r: r.profit)
        if best.profit > 0:
            print(f"  Best   \"{clip(best.project.name, 34)}\" "
                  f"{GREEN}+{money(best.profit)}{RESET}")
        if worst.profit < 0:
            print(f"  Worst  \"{clip(worst.project.name, 34)}\" "
                  f"{RED}{money(worst.profit)}{RESET}")

        print(f"\n  {BOLD}YOUR READ ON THE MARKET{RESET}")
        print(f"  {DIM}{'category':<16}{'backed':>7}{'you':>7}{'reality':>9}{RESET}")
        for category, backed, hits, hit_rate in game.scorecard():
            reality = game.stats.by_category.get(category, game.stats.overall)
            edge = GREEN if hit_rate > reality else DIM
            print(f"  {category:<16}{backed:>7}{edge}{hit_rate * 100:>6.0f}%{RESET}"
                  f"{DIM}{reality * 100:>8.0f}%{RESET}")

    print(f"\n  {BOLD}{icon} {rank}{RESET}")
    previous = read_scores().get(str(game.total_rounds))
    if previous is not None:
        print(f"  {DIM}Best {game.total_rounds}-round run so far: "
              f"{previous:+.0f}%{RESET}")
    if previous is None or game.roi > previous:
        write_best(game.total_rounds, game.roi)
        if game.roi > 0:
            print(f"  {YELLOW}New personal best over "
                  f"{game.total_rounds} rounds.{RESET}")
    print(f"\n{DIM}  github.com/wojciecholszewski | x.com/wojols{RESET}\n")


def main() -> None:
    clear()
    print(TITLE)
    print(f"{DIM}  Back real Kickstarter projects. Beat the odds.{RESET}")
    print(f"{DIM}  Loading projects…{RESET}", end="\r")
    projects, stats = load_data()
    print(f"{DIM}  {len(projects):,} real projects loaded, 2009–2017."
          f"{' ' * 10}{RESET}")
    print(f"{DIM}  Press H in-game for the rules.{RESET}")

    game = Game(projects, stats, total_rounds=choose_rounds())
    while not game.over:
        game.pay_upkeep()
        if game.bankrupt:
            break
        play_round(game)
        game.round += 1
    show_summary(game)


if __name__ == "__main__":
    main()
