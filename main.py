#!/usr/bin/env python3
"""
KickStrike — back real Kickstarter projects and find out how well you read a market.

Author: Wojciech Olszewski
GitHub: https://github.com/wojciecholszewski
X:      https://x.com/wojols
"""

from __future__ import annotations

import sys
import textwrap

import scores
from data import Project, load_data
from game import ENDLESS, MIN_STAKE, STARTING_CAPITAL, Game, Result

BOLD, DIM, RESET = "\033[1m", "\033[2m", "\033[0m"
GREEN, RED, YELLOW, CYAN = "\033[32m", "\033[31m", "\033[33m", "\033[36m"
WIDTH = 56
RULE = "─" * WIDTH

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

  {BOLD}ENDLESS{RESET}
  No round limit — you decide when to stop. But the market
  saturates: every round the odds tighten a little, and after
  roughly 110 rounds even the best card on the table is a losing
  bet. Your edge has a shelf life, so take the money before it
  expires. Cash out with X; go bust and you score nothing.

  {BOLD}COMMANDS{RESET}
    A          back A with 20% of your capital
    A 400      back A with $400
    A 25%      back A with 25% of your capital
    S          pass this round
    X          cash out and bank your score (endless only)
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
    print("  [3] 50 rounds — marathon")
    print(f"  [4] endless   — {DIM}play until you cash out or bust{RESET}")
    print(f"  [S] {DIM}high scores{RESET}\n")
    while True:
        choice = ask("(1/2/3/4): ").lower()
        if choice in ("q", "quit"):
            sys.exit(0)
        if choice == "s":
            show_scores()
            return choose_rounds()
        if choice in ("1", "2", "3", "4"):
            return (10, 20, 50, ENDLESS)[int(choice) - 1]
        print("  1, 2, 3 or 4.")


def show_offers(game: Game, offers: list[Project]) -> None:
    clear()
    print(f"{BOLD}{'═' * (WIDTH + 2)}{RESET}")
    counter = f"ROUND {game.round}" if game.endless \
        else f"ROUND {game.round}/{game.total_rounds}"
    print(BOLD + spread(counter, f"CAPITAL {money(game.capital)}") + RESET)
    print(f"{BOLD}{'═' * (WIDTH + 2)}{RESET}")
    print(f"{DIM}{spread('', f'running costs −{money(game.upkeep)}')}{RESET}")
    if game.market < 1.0:
        squeeze = (1.0 - game.market) * 100
        colour = RED if squeeze >= 25 else YELLOW
        print(f"  {colour}market saturation — odds down {squeeze:.0f}%{RESET}")
    print()

    for label, p in zip("ABC", offers):
        print(f"  {BOLD}[{label}]{RESET} {CYAN}\"{clip(p.name, 44)}\"{RESET}")
        print(f"      {DIM}{p.category} · {p.subcategory} · {p.country} · {p.year}{RESET}")
        line = (f"      Goal {YELLOW}{money(p.goal)}{RESET} · {p.days} days · "
                f"pays {BOLD}×{game.odds(p):.2f}{RESET}")
        if game.market < 1.0:
            line += f"  {DIM}(×{game.stats.odds(p):.2f} at start){RESET}"
        print(line)
        print()

    actions = "[S] pass   [X] cash out   [H] help   [Q] quit" if game.endless \
        else "[S] pass   [H] how to play   [Q] quit"
    print(f"  {DIM}{actions}{RESET}")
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
                  f"at ×{game.odds(best):.2f}.")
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
        if command == "x" and game.endless:
            print(f"\n  {BOLD}Cash out with {money(game.capital)} "
                  f"after {game.rounds_played} rounds? [y/N]{RESET}")
            if ask("").lower() in ("y", "yes"):
                game.cash_out()
                return
            show_offers(game, offers)
            continue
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


def show_scores() -> None:
    clear()
    print(f"\n{BOLD}{'═' * (WIDTH + 2)}")
    print("  HIGH SCORES")
    print(f"{'═' * (WIDTH + 2)}{RESET}\n")

    empty = True
    for mode in scores.MODES:
        runs = scores.for_mode(mode, limit=5)
        print(f"  {BOLD}{scores.mode_label(mode)}{RESET}")
        if not runs:
            print(f"  {DIM}no runs yet{RESET}\n")
            continue
        empty = False
        for place, run in enumerate(runs, start=1):
            result = money(run["capital"])
            detail = f"{run['roi']:+.0f}%"
            if mode == scores.ENDLESS:
                detail = f"{run['rounds']} rounds"
                if not run.get("cashed_out"):
                    detail += ", bust"
            colour = GREEN if run["capital"] > STARTING_CAPITAL else RED
            print(f"   {place}. {colour}{result:>10}{RESET}  {detail:<18}"
                  f"{DIM}{run.get('rank', '')} {run.get('date', '')}{RESET}")
        print()

    if empty:
        print(f"  {DIM}Play a run and it will show up here.{RESET}\n")
    input(f"{DIM}  press enter{RESET}")


def show_summary(game: Game) -> None:
    clear()
    icon, rank = game.rank()
    funded = sum(r.won for r in game.history)
    if game.bankrupt:
        headline = "  GAME OVER  —  WIPED OUT"
    elif game.cashed_out:
        headline = "  CASHED OUT"
    else:
        headline = "  GAME OVER"
    print(f"\n{BOLD}{'═' * (WIDTH + 2)}")
    print(headline)
    print(f"{'═' * (WIDTH + 2)}{RESET}\n")
    print(f"  Started    {money(STARTING_CAPITAL)}")
    colour = GREEN if game.capital > STARTING_CAPITAL else RED
    print(f"  Finished   {colour}{money(game.capital)}{RESET}")
    print(f"  ROI        {colour}{game.roi:+.0f}%{RESET}\n")
    print(f"  Backed {len(game.history)} projects · {funded} funded · "
          f"passed {game.passed} rounds")
    print(f"  {DIM}Running costs ate {money(game.upkeep_paid)}{RESET}")
    if game.endless:
        survived = f"  {DIM}Survived {game.rounds_played} rounds"
        if game.peak_capital > STARTING_CAPITAL:
            survived += f" · peaked at {money(game.peak_capital)}"
        print(survived + RESET)
        if game.bankrupt and game.peak_capital > game.capital * 2:
            print(f"  {YELLOW}You were up {money(game.peak_capital)} "
                  f"before it went.{RESET}")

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

    mode = scores.mode_of(game.total_rounds)
    previous = scores.best(mode)
    place = scores.record(mode, game.rounds_played, game.capital, game.roi,
                          rank, game.cashed_out)
    # A first-ever run tops an empty board by default; only call that a best
    # if there was something to beat, or the run actually made money.
    if place == 1 and (previous or game.capital > STARTING_CAPITAL):
        print(f"  {YELLOW}New best over {scores.mode_label(mode)}.{RESET}")
    elif place > 1:
        print(f"  {DIM}#{place} on your {scores.mode_label(mode)} board.{RESET}")
    if previous and place != 1:
        beat = money(previous["capital"]) if mode == scores.ENDLESS \
            else f"{previous['roi']:+.0f}%"
        print(f"  {DIM}Best so far: {beat}{RESET}")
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
        if not game.cashed_out:  # cashing out ends the round you were in
            game.round += 1
    show_summary(game)


if __name__ == "__main__":
    main()
