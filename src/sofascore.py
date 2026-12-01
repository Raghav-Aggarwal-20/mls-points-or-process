"""Sofascore context section for the README, built from data/sofascore_manual.csv.

Context only: nothing here feeds the decomposition, persistence or projection. The section
is written between two markers in README.md on every run, so its numbers always come from
the CSV (and from ASA's cached data where an ASA figure is set beside a Sofascore one).
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from src.fetch import DATA, NSH, ROOT

CSV = DATA / "sofascore_manual.csv"
README = ROOT / "README.md"
START, END = "<!-- sofascore:start -->", "<!-- sofascore:end -->"


def _lookup(df: pd.DataFrame):
    vals = df.set_index(["entity", "metric"]).value

    def get(entity: str, metric: str) -> float:
        return float(vals.loc[(entity, metric)])
    return get


def _n(x: float, dp: int = 2) -> str:
    """Integers print without decimals; everything else to `dp` places."""
    return f"{x:.0f}" if float(x).is_integer() else f"{x:.{dp}f}"


def _stale_note(s, t: dict) -> str:
    """Flag when the hand-entered Sofascore figures cover fewer games than the ASA data."""
    sofa_games = s("Nashville SC", "matches")
    asa_games = float(t["team_xg_2026"].set_index("team_id").loc[NSH, "count_games"])
    if sofa_games == asa_games:
        return ""
    extra = " (Sofascore's count includes playoff games)" if sofa_games > asa_games else ""
    return (f" *Sofascore figures cover {sofa_games:.0f} games{extra}; ASA figures cover {asa_games:.0f} "
            "regular-season games, so side-by-side numbers are not like for like.*")


def section(t: dict, keepers: pd.DataFrame) -> str:
    if not CSV.exists():
        return f"{START}\n_No `{CSV.name}` found: Sofascore context omitted._\n{END}"
    df = pd.read_csv(CSV)
    s = _lookup(df)
    captured = df.captured.max()

    sch = keepers[keepers.keeper == "Brian Schwake"].iloc[0]
    sur_g, sur_xg, sur_xgot = s("Sam Surridge", "goals"), s("Sam Surridge", "xg"), s("Sam Surridge", "xgot")
    muk_g, muk_xg, muk_xgot = s("Hany Mukhtar", "goals"), s("Hany Mukhtar", "xg"), s("Hany Mukhtar", "xgot")
    starts = s("Brian Schwake", "matches_started")
    per_start = (f", exactly 90 x his {_n(starts)} starts"
                 if s("Brian Schwake", "minutes") == 90 * starts else "")
    saved_in, let_in = s("Brian Schwake", "saves_inside_box"), s("Brian Schwake", "conceded_inside_box")

    lines = [
        START,
        "## Second opinion: Sofascore",
        "",
        f"*Context from Sofascore's MLS 2026 pages, read manually on {captured} (`data/{CSV.name}`). "
        "These figures do not enter any calculation.*" + _stale_note(s, t),
        "",
        f"- **Two models agree on Schwake.** ASA has him at +{sch.goals_prevented:.1f} goals prevented over the "
        f"regular season; Sofascore at +{_n(s('Brian Schwake', 'goals_prevented'))} over "
        f"{_n(s('Brian Schwake', 'matches_played'))} matches including the playoffs. Different models, same "
        f"verdict. Sofascore's average rating has him at {_n(s('Brian Schwake', 'avg_sofascore_rating'))}, "
        f"ahead of Mukhtar ({_n(s('Hany Mukhtar', 'avg_sofascore_rating'))}) and Surridge "
        f"({_n(s('Sam Surridge', 'avg_sofascore_rating'))}).",
        f"- **Where he stops shots.** He saved {_n(saved_in)} shots from inside the box and conceded "
        f"{_n(let_in)} there ({saved_in / (saved_in + let_in):.0%} saved), and saved "
        f"{_n(s('Brian Schwake', 'saves_outside_box'))} from outside it.",
        f"- **Penalties.** Opponents scored {_n(s('Nashville SC', 'penalty_goals_conceded'))} of the "
        f"{_n(s('Nashville SC', 'penalties_committed'))} penalties Nashville gave away. Penalty saves and misses "
        "are the least repeatable part of a keeper's record: a handful of kicks, mostly decided by a guess.",
        f"- **Errors.** Nashville made {_n(s('Nashville SC', 'errors_leading_to_shot'))} errors that led to a "
        f"shot and {_n(s('Nashville SC', 'errors_leading_to_goal'))} that led to a goal. Conceding that rarely "
        "from errors is not something to plan on repeating.",
        f"- **Surridge: {_n(sur_g)} goals vs {_n(sur_xgot)} xGOT.** xGOT (expected goals on target) adds "
        f"shot placement to xG. His {_n(sur_xg)} xG becomes {_n(sur_xgot)} once placement is counted, so "
        f"placement explains all of his finishing ({sur_g - sur_xgot:+.1f} beyond it). His goals come from "
        "where he puts the ball, not from keeper mistakes.",
        f"- **Mukhtar: {_n(muk_g)} goals vs {_n(muk_xgot)} xGOT,** about {muk_g - muk_xgot:+.1f} beyond "
        f"placement (his placement adds only {muk_xgot - muk_xg:+.1f} to {_n(muk_xg)} xG). Goals above xGOT "
        "are shots keepers should have saved, the part most likely to even out.",
        f"- **Woodwork.** Nashville hit the post or bar {_n(s('Nashville SC', 'hit_woodwork'))} times. xG "
        "already counts those chances, and they went in the books as misses, so the finishing term "
        "(goals minus xG) already reflects them.",
        "",
        "Where the two sources differ, it is mostly scope:",
        "",
        f"- **Goals conceded:** Sofascore has Schwake on {_n(s('Brian Schwake', 'goals_conceded'))}, over "
        f"{_n(s('Brian Schwake', 'matches_played'))} matches including the playoffs and counting own goals; "
        f"ASA has {sch.goals_conceded:.0f} shot goals over the regular season.",
        f"- **Minutes:** Sofascore {_n(s('Brian Schwake', 'minutes'))}{per_start}; "
        f"ASA {sch.minutes_played:.0f} for the regular season, including stoppage time.",
        END,
    ]
    return "\n".join(lines)


def write_into_readme(text: str) -> None:
    readme = README.read_text()
    if START not in readme:
        raise ValueError(f"README.md is missing the {START} marker")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    README.write_text(pattern.sub(lambda _: text, readme))
