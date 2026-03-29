#!/usr/bin/env python3
"""
KickStrike — Kickstarter entrepreneur simulator.

Author: Wojciech Olszewski
GitHub: https://github.com/wojciecholszewski
X:      https://x.com/wojols
"""

from cli import clear_screen, choose_lang, choose_rounds, choose_difficulty, run_game, BOLD, CYAN, DIM, RESET
from lang import set_lang, t
from data import init
from engine import GameEngine


def main():
    clear_screen()
    lang = choose_lang()
    set_lang(lang)

    clear_screen()
    print(f"""
{BOLD}
  ██╗  ██╗██╗ ██████╗██╗  ██╗
  ██║ ██╔╝██║██╔════╝██║ ██╔╝
  █████╔╝ ██║██║     █████╔╝
  ██╔═██╗ ██║██║     ██╔═██╗
  ██║  ██╗██║╚██████╗██║  ██╗
  ╚═╝  ╚═╝╚═╝ ╚═════╝╚═╝  ╚═╝
  {CYAN}S T R I K E{RESET}
{RESET}
{DIM}  {t('intro_subtitle')}
  {t('intro_data')}{RESET}
""")

    print(f"  {t('intro_line1')}")
    print(f"  {t('intro_line2')}")
    print(f"  {t('intro_line3')}\n")

    print(f"{DIM}  {t('intro_help_hint')}{RESET}\n")

    pool = init()
    print(f"  {DIM}{t('loaded_projects').format(n=f'{len(pool):,}')}{RESET}\n")

    rounds = choose_rounds()
    wallet = choose_difficulty()

    engine = GameEngine(pool=pool, wallet=wallet, total_rounds=rounds)
    run_game(engine)


if __name__ == "__main__":
    main()
