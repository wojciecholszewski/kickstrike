# KickStrike

A CLI game where you play as an entrepreneur launching projects on Kickstarter. Pick the right projects, manage your budget, and try to multiply your capital — powered by **326,000+ real Kickstarter projects**.

```
  ██╗  ██╗██╗ ██████╗██╗  ██╗
  ██║ ██╔╝██║██╔════╝██║ ██╔╝
  █████╔╝ ██║██║     █████╔╝
  ██╔═██╗ ██║██║     ██╔═██╗
  ██║  ██╗██║╚██████╗██║  ██╗
  ╚═╝  ╚═╝╚═╝ ╚═════╝╚═╝  ╚═╝
  S T R I K E
```

## Download & Play

Go to [Releases](../../releases) and download the binary for your OS. No installation needed.

| OS | File |
|----|------|
| macOS (Apple Silicon) | `kickstrike-macos-arm64` |
| Linux | `kickstrike-linux` |
| Windows | `kickstrike-windows.exe` |

**macOS/Linux:** after downloading, make it executable and run:
```bash
chmod +x kickstrike-macos-arm64
./kickstrike-macos-arm64
```

**Windows:** just double-click `kickstrike-windows.exe`.

**macOS Intel:** run from source (see below).

## Run from source

Requires Python 3.10+. No external dependencies.

```bash
git clone https://github.com/wojciecholszewski/kickstrike.git
cd kickstrike
python3 main.py
```

## How to play

Each round you see 3 project ideas (real Kickstarter data). You choose which to launch and how much to invest (10-30% of the project goal).

```
> A          launch project A (default 20%)
> A 10       launch project A, invest 10%
> B 30       launch project B, invest 30%
> A 15, B 10 launch both at once
> S          skip round
> H          help
> Q          quit
```

**Investment risk/reward:**
- 10% = low risk, 0.5x profit multiplier
- 20% = standard, 1x profit multiplier
- 30% = aggressive, 1.5x profit multiplier

Results come in after 1-3 rounds. If the project succeeds, you get your investment back plus a share of the surplus. If it fails, you lose everything you put in.

## Game features

- **326K+ real projects** from Kickstarter (2009-2017)
- **Random events** between rounds (TechCrunch articles, broken laptops, angel investors...)
- **Resolution twists** — 25% chance of a twist modifying your profit (Viral TikTok ×1.5, Production Problems ×0.5...)
- **Hot category** — a trending category appears every 5 rounds with +25% profit bonus
- **~60% of projects fail** — the game is hard, just like real entrepreneurship
- **4 languages** — English, Polish, Spanish, German
- **Ranks** — from Bankrupt to Unicorn Hunter

## Data

The game uses the [Kickstarter Projects dataset](https://mavenanalytics.io/data-playground) (374K projects, filtered to 326K with valid success/fail outcomes and goals $100-$500K).

## License

MIT
