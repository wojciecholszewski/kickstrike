"""Local high scores, kept in ~/.kickstrike."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

SCORE_FILE = Path.home() / ".kickstrike"
FORMAT_VERSION = 2
KEEP_PER_MODE = 10

ENDLESS = "endless"
MODES = ["10", "20", "50", ENDLESS]


def mode_of(total_rounds: int) -> str:
    """The scoreboard key for a run of this length."""
    return ENDLESS if total_rounds == 0 else str(total_rounds)


def mode_label(mode: str) -> str:
    return "endless" if mode == ENDLESS else f"{mode} rounds"


def _read_raw() -> dict:
    try:
        return json.loads(SCORE_FILE.read_text())
    except (OSError, ValueError):
        return {}


def load() -> list[dict]:
    """Every stored run, newest format or migrated from the old one."""
    raw = _read_raw()
    if not isinstance(raw, dict):
        return []
    if raw.get("version") == FORMAT_VERSION:
        return [r for r in raw.get("runs", []) if isinstance(r, dict)]

    # v1 stored a single best ROI per run length: {"10": 42.0}. ROI alone is
    # enough to recover the capital, since every run starts at $1,000.
    migrated = []
    for key, roi in raw.items():
        if key in MODES and isinstance(roi, (int, float)):
            migrated.append({"mode": key, "rounds": int(key), "roi": float(roi),
                             "capital": 1_000.0 + float(roi) * 10, "rank": "",
                             "date": ""})
    return migrated


def _write(runs: list[dict]) -> None:
    try:
        SCORE_FILE.write_text(json.dumps(
            {"version": FORMAT_VERSION, "runs": runs}, indent=1))
    except OSError:
        pass  # a read-only home is not a reason to lose the game you just played


def _rank_key(run: dict) -> float:
    """Endless is judged on money made; fixed lengths on return."""
    return run["capital"] if run["mode"] == ENDLESS else run["roi"]


def for_mode(mode: str, limit: int = KEEP_PER_MODE) -> list[dict]:
    runs = [r for r in load() if r.get("mode") == mode]
    return sorted(runs, key=_rank_key, reverse=True)[:limit]


def best(mode: str) -> dict | None:
    top = for_mode(mode, 1)
    return top[0] if top else None


def record(mode: str, rounds: int, capital: float, roi: float,
           rank: str, cashed_out: bool = False) -> int:
    """Store a finished run. Returns its 1-based place, or 0 if it missed the board."""
    run = {"mode": mode, "rounds": rounds, "capital": round(capital, 2),
           "roi": round(roi, 1), "rank": rank, "cashed_out": cashed_out,
           "date": date.today().isoformat()}
    runs = load()
    runs.append(run)

    kept: list[dict] = []
    place = 0
    for m in MODES:
        ranked = sorted((r for r in runs if r.get("mode") == m),
                        key=_rank_key, reverse=True)
        if m == mode:
            for i, r in enumerate(ranked[:KEEP_PER_MODE], start=1):
                if r is run:
                    place = i
        kept.extend(ranked[:KEEP_PER_MODE])
    _write(kept)
    return place
