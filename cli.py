import time
from engine import GameEngine, CompletedProject, Event
from data import Project
from lang import t, get_event_text, get_twist_text

# ANSI colors
BOLD = "\033[1m"
DIM = "\033[2m"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
MAGENTA = "\033[35m"
RESET = "\033[0m"
CLEAR = "\033[2J\033[H"


def clear_screen():
    print(CLEAR, end="")


def fmt_money(amount: float) -> str:
    if amount >= 0:
        return f"${amount:,.0f}"
    return f"-${abs(amount):,.0f}"


def show_header(engine: GameEngine):
    s = engine.state
    active_count = len(s.active_projects)
    print(f"{BOLD}{'═' * 56}{RESET}")
    print(f"{BOLD}  {t('round_label')} {s.current_round}/{s.total_rounds}"
          f"{'':>20}{t('wallet_label')}: {GREEN}{fmt_money(s.wallet)}{RESET}")
    if s.hot_category:
        print(f"  {YELLOW}🔥 {t('hot_trending').format(cat=s.hot_category)}{RESET}")
    if active_count > 0:
        pending_info = ", ".join(
            f"{a.project.name[:20]}({a.rounds_left}r)"
            for a in s.active_projects
        )
        print(f"{DIM}  {t('active_projects').format(n=active_count, info=pending_info)}{RESET}")
    print(f"{BOLD}{'═' * 56}{RESET}")
    print()


def show_project(label: str, p: Project, hot_category: str | None):
    is_hot = hot_category and p.category == hot_category
    hot_tag = f" {YELLOW}🔥{RESET}" if is_hot else ""
    print(f"  {BOLD}[{label}]{RESET} {CYAN}\"{p.name[:50]}\"{RESET}{hot_tag}")
    print(f"      {p.subcategory} | {p.country}")
    print(f"      {t('goal_label')}: {YELLOW}{fmt_money(p.goal)}{RESET} | {t('campaign_label')}: {p.days} {t('days')}")
    cost_min = p.goal * 0.10
    cost_max = p.goal * 0.30
    print(f"      {t('your_cost')}: {fmt_money(cost_min)} — {fmt_money(cost_max)} {DIM}(10-30% {t('of_goal')}){RESET}")
    print()


def show_actions():
    print(f"  {BOLD}[S]{RESET} SKIP    {BOLD}[H]{RESET} HELP    {BOLD}[Q]{RESET} QUIT")
    print()


def show_event(event: Event):
    name, desc = get_event_text(event.name)
    print(f"\n{BOLD}{'─' * 56}{RESET}")
    print(f"  {event.emoji}  {BOLD}{name}{RESET}")
    print(f"  {desc}")
    if event.effect == "wallet":
        pct = f"{abs(event.value)*100:.0f}"
        if event.value > 0:
            print(f"  {GREEN}{t('event_wallet_plus').format(pct=pct)}{RESET}")
        else:
            print(f"  {RED}{t('event_wallet_minus').format(pct=pct)}{RESET}")
    elif event.effect == "active_bonus":
        print(f"  {GREEN}{t('event_active_bonus').format(val=f'{event.value:.1f}')}{RESET}")
    elif event.effect == "active_penalty":
        print(f"  {RED}{t('event_active_penalty').format(val=f'{event.value:.1f}')}{RESET}")
    elif event.effect == "info":
        print(f"  {DIM}{t('event_no_effect')}{RESET}")
    print(f"{'─' * 56}")
    time.sleep(1)


def show_help():
    clear_screen()
    print(f"""
{BOLD}{'═' * 56}
  {t('help_title')}
{'═' * 56}{RESET}

  {BOLD}{t('help_goal')}{RESET} {t('help_goal_text')}

  {BOLD}{t('help_launch')}{RESET}
{t('help_launch_text')}

  {BOLD}{t('help_invest')}{RESET}
{t('help_invest_text')}

  {BOLD}{t('help_results')}{RESET}
{t('help_results_text')}

    {t('help_example')}
      Surplus:     $10,000 ($15,000 - $5,000)
      KS fee:      $1,200 (8% × $15,000)
      Net:         $8,800
      Multiplier:  1x (20%)
      {t('profit_label')}:       $8,800

  {BOLD}{t('help_events')}{RESET}
{t('help_events_text')}

  {BOLD}🔥 {t('help_hot')}{RESET}
{t('help_hot_text')}

  {BOLD}{t('help_twists')}{RESET}
{t('help_twists_text')}

  {BOLD}{t('help_other')}{RESET}
{t('help_other_text')}

{BOLD}{'═' * 56}{RESET}
""")
    input(f"{DIM}  {t('press_enter_back')}{RESET}")


def get_input(prompt: str) -> str:
    try:
        return input(f"{BOLD}> {prompt}{RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "quit"


def show_resolved(resolved: list[CompletedProject]):
    if not resolved:
        return
    print(f"\n{BOLD}{'─' * 56}{RESET}")
    print(f"{BOLD}  {t('results_header')}{RESET}\n")
    for c in resolved:
        p = c.project
        if p.is_success:
            mult = p.pledged / p.goal if p.goal > 0 else 0
            if mult >= 5:
                tag = f"{MAGENTA}VIRAL HIT!{RESET}"
            else:
                tag = f"{GREEN}{t('go_success').upper()}{RESET}"
            print(f"  {tag} \"{p.name[:45]}\"")
            print(f"    {t('goal_label')}: {fmt_money(p.goal)} → {t('collected')}: {GREEN}{fmt_money(p.pledged)}{RESET} ({mult:.1f}x)")
            print(f"    Backers: {p.backers:,}")
            if c.twist:
                tw_name, tw_desc = get_twist_text(c.twist.name)
                print(f"    {c.twist.emoji} {BOLD}{tw_name}{RESET}: {tw_desc} (×{c.twist.multiplier})")
            print(f"    {t('your_investment')}: {fmt_money(c.investment)} → {t('profit_label')}: {GREEN}{fmt_money(c.profit)}{RESET}")
        else:
            funded = p.funded_pct
            print(f"  {RED}FAIL{RESET} \"{p.name[:45]}\"")
            print(f"    {t('goal_label')}: {fmt_money(p.goal)} → {t('collected')}: {RED}{fmt_money(p.pledged)}{RESET} ({funded:.0f}%)")
            if c.twist:
                tw_name, tw_desc = get_twist_text(c.twist.name)
                print(f"    {c.twist.emoji} {BOLD}{tw_name}{RESET}: {tw_desc}")
                print(f"    {t('loss_label')}: {YELLOW}{fmt_money(-c.profit)}{RESET} {DIM}({t('instead_of')} {fmt_money(c.investment)}){RESET}")
            else:
                print(f"    {t('loss_label')}: {RED}{fmt_money(c.investment)}{RESET}")
        print()
    print(f"{'─' * 56}")
    input(f"{DIM}  {t('press_enter')}{RESET}")


def show_game_over(engine: GameEngine):
    s = engine.state
    roi = ((s.wallet - s.starting_wallet) / s.starting_wallet) * 100
    icon, rank = engine.get_rank()

    total_launched = len(s.completed)
    successes = sum(1 for c in s.completed if c.project.is_success)
    fails = total_launched - successes
    virals = sum(1 for c in s.completed if c.project.is_success and c.project.multiplier >= 5)
    twists = sum(1 for c in s.completed if c.twist)
    best = max(s.completed, key=lambda c: c.profit) if s.completed else None
    worst = min(s.completed, key=lambda c: c.profit) if s.completed else None

    clear_screen()
    print(f"\n{BOLD}{'═' * 56}{RESET}")
    print(f"{BOLD}  {t('game_over')}{RESET}")
    print(f"{'═' * 56}\n")

    print(f"  {t('go_start')}:        {fmt_money(s.starting_wallet)}")
    print(f"  {t('go_end')}:       {GREEN if s.wallet > s.starting_wallet else RED}{fmt_money(s.wallet)}{RESET}")
    print(f"  ROI:          {GREEN if roi > 0 else RED}{roi:+.0f}%{RESET}")
    print()
    print(f"  {t('go_projects').format(n=total_launched)}")
    print(f"  {t('go_success')}:       {GREEN}{successes}{RESET}")
    if virals:
        print(f"  Viral hits:   {MAGENTA}{virals}{RESET}")
    print(f"  {t('go_failed')}:       {RED}{fails}{RESET}")
    print(f"  {t('go_skipped').format(n=s.skipped_rounds)}")
    print(f"  {t('go_twists')}:       {twists}")
    print(f"  {t('go_events')}:   {len(s.events_log)}")
    print()

    if best and best.profit > 0:
        print(f"  {t('go_best')}:    \"{best.project.name[:35]}\" ({GREEN}+{fmt_money(best.profit)}{RESET})")
    if worst and worst.profit < 0:
        print(f"  {t('go_worst')}:    \"{worst.project.name[:35]}\" ({RED}{fmt_money(worst.profit)}{RESET})")
    print()
    print(f"  {BOLD}{icon} {t('go_rank')}: {rank}{RESET}")
    print(f"\n{'═' * 56}")
    print(f"{DIM}  github.com/wojciecholszewski | x.com/wojols{RESET}\n")


def choose_lang() -> str:
    print(f"\n{BOLD}  Choose language:{RESET}\n")
    print(f"  [1] English")
    print(f"  [2] Polski")
    print(f"  [3] Español")
    print(f"  [4] Deutsch\n")
    while True:
        choice = get_input("(1/2/3/4): ")
        if choice == "1":
            return "en"
        if choice == "2":
            return "pl"
        if choice == "3":
            return "es"
        if choice == "4":
            return "de"
        if choice == "quit":
            raise SystemExit
        print("  1 / 2 / 3 / 4")


def choose_rounds() -> int:
    print(f"\n{BOLD}  {t('choose_rounds')}{RESET}\n")
    print(f"  [1] {t('rounds_10')}")
    print(f"  [2] {t('rounds_20')}")
    print(f"  [3] {t('rounds_50')}\n")
    while True:
        choice = get_input(t("choose_prompt"))
        if choice == "1":
            return 10
        if choice == "2":
            return 20
        if choice == "3":
            return 50
        if choice == "quit":
            raise SystemExit
        print(f"  {t('invalid_123')}")


def choose_difficulty() -> float:
    print(f"\n{BOLD}  {t('choose_difficulty')}{RESET}\n")
    print(f"  [1] {t('diff_hard')}")
    print(f"  [2] {t('diff_normal')}")
    print(f"  [3] {t('diff_easy')}\n")
    while True:
        choice = get_input(t("choose_prompt"))
        if choice == "1":
            return 500
        if choice == "2":
            return 1000
        if choice == "3":
            return 5000
        if choice == "quit":
            raise SystemExit
        print(f"  {t('invalid_123')}")


def _parse_project_choices(raw: str, num_offers: int) -> list[tuple[int, int]]:
    """Parse input like 'A', 'A 15', 'A 10, B 25' into [(index, pct), ...]."""
    labels = "ABC"[:num_offers]
    choices = []
    parts = [p.strip() for p in raw.split(",")]
    for part in parts:
        tokens = part.split()
        if not tokens:
            continue
        letter = tokens[0]
        if len(letter) != 1 or letter not in labels:
            continue
        idx = labels.index(letter)
        pct = 20
        if len(tokens) > 1:
            try:
                pct = int(tokens[1])
            except ValueError:
                pass
        pct = max(10, min(30, pct))
        choices.append((idx, pct))
    return choices


def play_round(engine: GameEngine, offers: list[Project]):
    clear_screen()
    show_header(engine)

    if not offers:
        print(f"  {DIM}{t('no_projects')}{RESET}")
        engine.skip_round()
        return

    if engine.state.wallet <= 0:
        can_afford = any(p.goal * 0.10 <= engine.state.wallet for p in offers)
        if not can_afford and engine.state.active_projects:
            print(f"  {DIM}{t('no_funds')}{RESET}")
            time.sleep(0.5)
            engine.skip_round()
            return

    print(f"  {BOLD}{t('project_ideas')}{RESET}\n")
    labels = "ABC"
    for i, p in enumerate(offers):
        show_project(labels[i], p, engine.state.hot_category)

    show_actions()

    while True:
        raw = get_input(t("input_prompt")).upper()

        if raw == "QUIT" or raw == "Q":
            raise SystemExit

        if raw == "H":
            show_help()
            clear_screen()
            show_header(engine)
            print(f"  {BOLD}{t('project_ideas')}{RESET}\n")
            for i, p in enumerate(offers):
                show_project(labels[i], p, engine.state.hot_category)
            show_actions()
            continue

        if raw == "S":
            engine.skip_round()
            return

        choices = _parse_project_choices(raw, len(offers))
        if choices:
            indices = [idx for idx, _ in choices]
            if len(set(indices)) != len(indices):
                print(f"  {RED}{t('duplicate_project')}{RESET}")
                continue

            total_cost = 0
            launch_plan = []
            for idx, pct in choices:
                project = offers[idx]
                cost = project.goal * (pct / 100)
                total_cost += cost
                launch_plan.append((project, pct, cost))

            if total_cost > engine.state.wallet:
                print(f"  {RED}{t('too_expensive').format(cost=fmt_money(total_cost), have=fmt_money(engine.state.wallet))}{RESET}")
                continue

            for project, pct, cost in launch_plan:
                active = engine.launch_project(project, pct)
                unit = t("round_one") if active.rounds_left == 1 else t("rounds_many")
                print(f"\n  {GREEN}{t('launched').format(name=project.name[:40])}{RESET}")
                print(f"  {t('invested').format(amount=fmt_money(active.investment), pct=pct)}")
                print(f"  {t('result_in').format(n=active.rounds_left, unit=unit)}")

            time.sleep(1)
            return

        print(f"  {DIM}{t('input_hint')}{RESET}")


def run_game(engine: GameEngine):
    offers = engine.get_offers(count=3)

    while not engine.state.is_game_over:
        play_round(engine, offers)

        resolved, event = engine.advance_round()

        if event:
            show_event(event)

        if resolved:
            show_resolved(resolved)

        if engine.state.wallet <= 0 and not engine.state.active_projects:
            break

        if not engine.state.is_game_over:
            offers = engine.get_offers(count=3)

    remaining = engine.force_resolve_remaining()
    if remaining:
        print(f"\n{BOLD}  {t('end_resolving')}{RESET}")
        time.sleep(1)
        show_resolved(remaining)

    show_game_over(engine)
