# KickStrike

A CLI betting game played on **326,000 real Kickstarter campaigns**. Each round you see three projects that actually launched between 2009 and 2017. Back one. Find out immediately whether it got funded.

```
  ██╗  ██╗██╗ ██████╗██╗  ██╗
  ██║ ██╔╝██║██╔════╝██║ ██╔╝
  █████╔╝ ██║██║     █████╔╝
  ██╔═██╗ ██║██║     ██╔═██╗
  ██║  ██╗██║╚██████╗██║  ██╗
  ╚═╝  ╚═╝╚═╝ ╚═════╝╚═╝  ╚═╝
  S T R I K E
```

## The idea

**The odds are set by the goal, and only the goal.** A $90,000 campaign pays about ×7 because most big campaigns miss; a $900 one pays about ×1.7.

But the goal is not the only thing that decides whether a campaign gets funded. Four other things on the card decide it too, and the odds know nothing about any of them:

| signal | best | worst |
|---|---|---|
| subcategory | Indie Rock 68%, Tabletop Games 67% | Apps 7%, Web 8% |
| campaign length | under 20 days 50% | 46–60 days 28% |
| country | United States 42% | Germany 27% |
| year | 2011 was 51% | 2015 was 32% |

That gap is the entire game: **find the projects the odds are underrating.** Note that Technology as a whole gets funded 24% of the time — but that averages Gadgets together with Apps at 7%, which is why the subcategory on each card is the single most valuable thing on it.

After every round you get a reality check — the real historical rate you could have used — plus which of the three offers was actually the best value.

## Download & play

Grab a binary from [Releases](../../releases). No installation.

| OS | File |
|----|------|
| macOS (Apple Silicon) | `kickstrike-macos-arm64` |
| Linux | `kickstrike-linux` |
| Windows | `kickstrike-windows.exe` |

```bash
chmod +x kickstrike-macos-arm64 && ./kickstrike-macos-arm64
```

## Run from source

Python 3.9+, no dependencies. That floor is deliberate — 3.9 is what macOS ships, so `git clone && python3 main.py` works without installing anything.

```bash
git clone https://github.com/wojciecholszewski/kickstrike.git
cd kickstrike && python3 main.py
```

## Commands

```
A          back A with 20% of your capital
A 400      back A with $400
A 25%      back A with 25% of your capital
S          pass this round
X          cash out and bank your score (endless only)
H          help
Q          quit
```

You start with $1,000 and pick a run of 10, 20, 50 rounds or endless. Back a funded project and your stake is multiplied by its odds; back a failed one and the stake is gone. Below $10 you are wiped out.

Every round charges a small running cost whether you play or not, scaled so that a whole game costs about 15% of your starting capital at any length. Waiting for a good card is a real option; waiting forever is not.

The end screen scores you category by category — how often your picks got funded versus how often that category really does. That is the readout of whether you learned anything.

## Does skill actually matter?

Yes, and it is measurable. Simulating 6,000 twenty-round runs at a flat 20% stake:

| player | median finish | runs in profit |
|---|---|---|
| reads every signal | $1,428 | 62% |
| reads category only | $1,059 | 52% |
| sits out every round | $840 | 0% |
| picks blind | $360 | 21% |
| chases the long odds | $62 | 2% |

The house takes 3%, so betting at random bleeds slowly and betting badly bleeds fast. Reading the market wins — and reading the subcategory rather than just the category is most of the difference.

## Endless

No round limit. You stop when you decide to, with `X`.

The catch is that **the market saturates**: every round the odds tighten by 0.1%, and after roughly 110 rounds even the best card on the table is a losing bet. Your edge has a shelf life. Running costs become a slice of your capital rather than a flat fee, so a big bankroll is expensive to sit on.

That makes the exit the real decision. Same skilled player, 1,500 runs, only the stopping point changes:

| when they stop | median | in profit | busted | top 10% |
|---|---|---|---|---|
| cash out at 40 rounds | $1,467 | 60% | 0% | $11,639 |
| cash out at 80 rounds | **$1,686** | 60% | 2% | **$27,375** |
| never stop | $74 | 22% | **39%** | $8,042 |

Playing well and playing too long still ends in a wipeout four times out of ten. Go bust and you score nothing — the run is banked only if you cash out.

## High scores

Kept in `~/.kickstrike`, top 10 per mode, shown from the menu with `S`. Fixed-length runs are ranked by ROI; endless runs by the money you actually walked away with, so a short profitable exit beats a long one that ended in a bust.

## Data

[Kickstarter Projects dataset](https://mavenanalytics.io/data-playground) — 374K campaigns, filtered to 326K with a decided outcome and a goal between $100 and $500K. Success rates and odds are computed from the full set at startup, so every number in the game is real.

First run parses the CSV in about two seconds and caches the result to `~/.kickstrike-cache`; after that it starts in under half a second. Delete the file to force a reparse.

## Layout

| file | what it does |
|---|---|
| `data.py` | loads the CSV, computes the historical rates and the odds |
| `game.py` | game state — one decision per round, resolved immediately |
| `main.py` | terminal UI and the round loop |
| `scores.py` | local high scores in `~/.kickstrike` |
| `test_kickstrike.py` | tests, including that skill still beats luck |

```bash
python3 -m unittest -v
```

Most tests build a synthetic pool and run without the dataset; the balance tests need the real CSV and skip without it.

## License

MIT
