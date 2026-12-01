"""Nashville 2026: how much of the goal difference is repeatable chance quality,
and how much is finishing / goalkeeping that may regress?

Three pieces:
1. decompose()   - split Nashville's goal difference into xG difference + three "conversion" terms
2. persistence() - year-N vs year-N+1 correlations across MLS 2013-2025 for each term
3. project()     - shrink each Nashville term by its year-to-year r -> forward-looking rates
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from src.fetch import NSH, SEASON

LAST_FULL_SEASON = 2026  # N+1 in persistence pairs must be a complete regular season


# ---------------------------------------------------------------- helpers

def _names(t: dict) -> tuple[dict, dict]:
    teams = t["teams"].set_index("team_id")["team_abbreviation"].to_dict()
    players = t["players"].set_index("player_id")["player_name"].to_dict()
    return teams, players


def team_seasons(t: dict) -> pd.DataFrame:
    """One row per team-season with the four goal-difference components (season totals)."""
    team = pd.concat([
        t["team_xg_hist"][t["team_xg_hist"].season_name != SEASON],
        t["team_xg_2026"].assign(season_name=SEASON),
    ], ignore_index=True)
    gk = (t["keeper_xg_hist_by_team"]
          .groupby(["team_id", "season_name"], as_index=False)["xgoals_gk_faced"].sum())
    df = team.merge(gk, on=["team_id", "season_name"], how="left")
    df["season"] = df.season_name.astype(int)
    # GD = xGD + finishing + opponent shooting + goalkeeping   (exact identity)
    df["finishing"] = df.goals_for - df.xgoals_for                  # our shots: goals above xG
    df["opp_shooting"] = df.xgoals_against - df.xgoals_gk_faced     # opp. xG lost to misses / blocks / poor placement
    df["goalkeeping"] = df.xgoals_gk_faced - df.goals_against       # goals prevented by our keepers
    for c in ["goals_for", "xgoals_for", "goals_against", "xgoals_against", "goal_difference",
              "xgoal_difference", "finishing", "opp_shooting", "goalkeeping", "points", "xpoints"]:
        df[f"{c}_pg"] = df[c] / df.count_games
    return df


# ---------------------------------------------------------------- 1. decomposition

def decompose(t: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    teams, _ = _names(t)
    ts = team_seasons(t)
    cur = ts[ts.season_name == SEASON].copy()
    cur.insert(0, "team", cur.team_id.map(teams))
    cur.insert(1, "team_name", cur.team_id.map(t["teams"].set_index("team_id").team_name))
    cur["is_nashville"] = cur.team_id == NSH
    for c, asc in [("points", False), ("xpoints", False), ("xgoal_difference_pg", False),
                   ("goals_against", True), ("xgoals_against", True), ("xgoals_for", False),
                   ("goals_for", False)]:
        cur[f"rank_{c}"] = cur[c].rank(ascending=asc, method="min").astype(int)
    cur["points_minus_xpoints"] = cur.points - cur.xpoints
    cur["rank_points_minus_xpoints"] = cur.points_minus_xpoints.rank(ascending=False, method="min").astype(int)

    n = cur[cur.is_nashville].iloc[0]
    parts = pd.DataFrame([
        ("xG difference (chance creation - chance conceded)", n.xgoal_difference, "repeatable"),
        ("Finishing: goals scored above xG", n.finishing, "conversion"),
        ("Opponent shooting: opp. xG that never became on-target danger", n.opp_shooting, "conversion"),
        ("Goalkeeping: goals prevented on shots on target", n.goalkeeping, "conversion"),
    ], columns=["component", "goals", "type"])
    parts["per_game"] = parts.goals / n.count_games
    parts["share_of_gd"] = parts.goals / n.goal_difference
    team_cols = ["team", "team_name", "team_id", "is_nashville", "count_games", "points", "xpoints", "points_minus_xpoints",
                 "goals_for", "xgoals_for", "goals_against", "xgoals_against", "xgoals_gk_faced",
                 "goal_difference", "xgoal_difference", "finishing", "opp_shooting", "goalkeeping",
                 "shots_for", "shots_against"] + [c for c in cur.columns if c.endswith("_pg") or c.startswith("rank_")]
    return cur[team_cols].sort_values("points", ascending=False).round(3), parts.round(3)


# ---------------------------------------------------------------- 2. persistence

def _pairs(df: pd.DataFrame, key: str, value: str, metric: str, level: str) -> pd.DataFrame:
    df = df[["season", key, value]].dropna()
    nxt = df.assign(season=df.season - 1).rename(columns={value: "next"})
    p = df.merge(nxt, on=["season", key]).rename(columns={value: "this", key: "entity_id"})
    p = p[p.season + 1 <= LAST_FULL_SEASON]
    return p.assign(metric=metric, level=level)[["level", "metric", "entity_id", "season", "this", "next"]]


def persistence(t: dict, min_minutes: int = 900, min_shots: int = 20, min_gk_minutes: int = 1500):
    ph = t["player_xg_hist"].assign(season=lambda d: d.season_name.astype(int))
    ph = ph[(ph.minutes_played >= min_minutes) & (ph.shots >= min_shots)].copy()
    ph["xg_p90"] = ph.xgoals / ph.minutes_played * 90
    ph["g_minus_xg"] = ph.goals - ph.xgoals

    kh = t["keeper_xg_hist"].assign(season=lambda d: d.season_name.astype(int))
    kh = kh[kh.minutes_played >= min_gk_minutes].copy()
    kh["gp_p90"] = (kh.xgoals_gk_faced - kh.goals_conceded) / kh.minutes_played * 90

    ts = team_seasons(t)
    pairs = pd.concat([
        _pairs(ph, "player_id", "xg_p90", "Player xG per 90 (control)", "player"),
        _pairs(ph, "player_id", "g_minus_xg", "Player finishing (goals - xG)", "player"),
        _pairs(kh, "player_id", "gp_p90", "Keeper goals prevented per 90", "keeper"),
        _pairs(ts, "team_id", "xgoal_difference_pg", "Team xG difference per game (control)", "team"),
        _pairs(ts, "team_id", "finishing_pg", "Team finishing per game", "team"),
        _pairs(ts, "team_id", "opp_shooting_pg", "Team opponent-shooting per game", "team"),
        _pairs(ts, "team_id", "goalkeeping_pg", "Team goalkeeping per game", "team"),
    ], ignore_index=True)

    rows = []
    for (level, metric), g in pairs.groupby(["level", "metric"], sort=False):
        r = g["this"].corr(g["next"])
        lo, hi = _fisher_ci(r, len(g))
        rows.append(dict(level=level, metric=metric, n_pairs=len(g), r=r, ci_low=lo, ci_high=hi,
                         seasons=f"{g.season.min()}-{g.season.max() + 1}"))
    return pairs.round(4), pd.DataFrame(rows).round(3)


def sensitivity(t: dict) -> pd.DataFrame:
    """Does the conclusion depend on the sample filters? Re-run r under stricter thresholds."""
    rows = []
    for ms in (20, 40, 60, 80):
        _, r = persistence(t, min_shots=ms)
        x = r.set_index("metric").loc["Player finishing (goals - xG)"]
        rows.append(dict(metric="Player finishing (goals - xG)", filter=f">= {ms} shots both seasons",
                         n_pairs=x.n_pairs, r=x.r))
    for mm in (1500, 2000, 2500):
        _, r = persistence(t, min_gk_minutes=mm)
        x = r.set_index("metric").loc["Keeper goals prevented per 90"]
        rows.append(dict(metric="Keeper goals prevented per 90", filter=f">= {mm} minutes both seasons",
                         n_pairs=x.n_pairs, r=x.r))
    return pd.DataFrame(rows)


def _fisher_ci(r: float, n: int, z: float = 1.96) -> tuple[float, float]:
    f, se = np.arctanh(r), 1 / math.sqrt(n - 3)
    return float(np.tanh(f - z * se)), float(np.tanh(f + z * se))


# ---------------------------------------------------------------- 3. projection

def project(team: pd.DataFrame, parts: pd.DataFrame, rtab: pd.DataFrame) -> pd.DataFrame:
    """Regression to the mean: keep r x (this year's over-performance) of each conversion term.

    Team finishing / opponent shooting use team-level r. Goalkeeping uses keeper-level r
    (same keeper, so roster turnover in the team-level number doesn't apply).
    """
    n = team[team.is_nashville].iloc[0]
    r = rtab.set_index("metric")["r"]
    keep = {
        "finishing": r["Team finishing per game"],
        "opp_shooting": r["Team opponent-shooting per game"],
        "goalkeeping": r["Keeper goals prevented per 90"],
    }
    gf_proj = n.xgoals_for_pg + max(keep["finishing"], 0) * n.finishing_pg
    ga_proj = n.xgoals_against_pg - max(keep["opp_shooting"], 0) * n.opp_shooting_pg \
        - max(keep["goalkeeping"], 0) * n.goalkeeping_pg
    scen = pd.DataFrame([
        ("Actual 2026 results", n.goals_for_pg, n.goals_against_pg),
        ("Pure xG (all conversion luck)", n.xgoals_for_pg, n.xgoals_against_pg),
        ("Projected (regressed by year-to-year r)", gf_proj, ga_proj),
    ], columns=["scenario", "gf_per_game", "ga_per_game"])
    scen["gd_per_game"] = scen.gf_per_game - scen.ga_per_game
    probs = scen.apply(lambda s: _poisson_wdl(s.gf_per_game, s.ga_per_game), axis=1, result_type="expand")
    scen[["p_win_90", "p_draw_90", "p_loss_90"]] = probs
    scen.attrs["kept_share"] = keep
    return scen.round(3)


def _poisson_wdl(lam_for: float, lam_against: float, max_goals: int = 12) -> tuple[float, float, float]:
    """Independent-Poisson W/D/L for one 90-minute game vs an average-strength opponent."""
    k = np.arange(max_goals + 1)
    pf = np.exp(-lam_for) * lam_for ** k / np.array([math.factorial(i) for i in k])
    pa = np.exp(-lam_against) * lam_against ** k / np.array([math.factorial(i) for i in k])
    m = np.outer(pf, pa)
    return float(np.tril(m, -1).sum()), float(np.trace(m)), float(np.triu(m, 1).sum())


# ---------------------------------------------------------------- player & keeper tables

def player_table(t: dict) -> pd.DataFrame:
    _, names = _names(t)
    ph = t["player_xg_hist"]
    cur = ph[(ph.season_name == SEASON) & ph.team_id.str.contains(NSH)].copy()
    pens = t["player_xg_2026_pens"].set_index("player_id")
    cur["pen_goals"] = cur.player_id.map(pens.goals).fillna(0)
    cur["pen_xg"] = cur.player_id.map(pens.xgoals).fillna(0)
    cur["np_goals"] = cur.goals - cur.pen_goals
    cur["np_xg"] = cur.xgoals - cur.pen_xg
    cur["g_minus_xg"] = cur.goals - cur.xgoals
    cur["np_g_minus_xg"] = cur.np_goals - cur.np_xg
    cur["xg_p90"] = cur.xgoals / cur.minutes_played * 90
    prior = ph[(ph.season_name.astype(int) < int(SEASON))].groupby("player_id").agg(
        prior_seasons=("season_name", "nunique"), prior_goals=("goals", "sum"),
        prior_xg=("xgoals", "sum"), prior_shots=("shots", "sum"))
    cur = cur.join(prior, on="player_id")
    cur["prior_g_minus_xg"] = cur.prior_goals - cur.prior_xg
    cur["prior_g_minus_xg_per_100_shots"] = cur.prior_g_minus_xg / cur.prior_shots * 100
    cur.insert(0, "player", cur.player_id.map(names))
    cols = ["player", "player_id", "general_position", "minutes_played", "shots", "goals", "xgoals",
            "g_minus_xg", "pen_goals", "pen_xg", "np_goals", "np_xg", "np_g_minus_xg", "xg_p90",
            "primary_assists", "xassists", "prior_seasons", "prior_goals", "prior_xg",
            "prior_g_minus_xg", "prior_g_minus_xg_per_100_shots"]
    return cur[cols].sort_values("goals", ascending=False).round(3)


def player_history(t: dict, player_ids: list[str]) -> pd.DataFrame:
    _, names = _names(t)
    ph = t["player_xg_hist"]
    h = ph[ph.player_id.isin(player_ids)].copy()
    h.insert(0, "player", h.player_id.map(names))
    h["g_minus_xg"] = h.goals - h.xgoals
    return h[["player", "season_name", "team_id", "minutes_played", "shots", "goals", "xgoals", "g_minus_xg"]] \
        .sort_values(["player", "season_name"]).round(3)


def keeper_table(t: dict, min_minutes: int = 900) -> pd.DataFrame:
    teams, names = _names(t)
    kh = t["keeper_xg_hist_by_team"]
    k = kh[(kh.season_name == SEASON)].copy()
    k["goals_prevented"] = k.xgoals_gk_faced - k.goals_conceded
    k["gp_p90"] = k.goals_prevented / k.minutes_played * 90
    k["save_pct"] = k.saves / k.shots_faced
    k.insert(0, "keeper", k.player_id.map(names))
    k.insert(1, "team", k.team_id.map(teams))
    k["is_nashville"] = k.team_id == NSH
    qual = k[k.minutes_played >= min_minutes].copy()
    qual["rank_goals_prevented"] = qual.goals_prevented.rank(ascending=False, method="min").astype(int)
    k = k.merge(qual[["player_id", "team_id", "rank_goals_prevented"]], on=["player_id", "team_id"], how="left")
    cols = ["keeper", "team", "player_id", "team_id", "is_nashville", "minutes_played", "shots_faced", "saves",
            "save_pct", "goals_conceded", "xgoals_gk_faced", "goals_prevented", "gp_p90", "rank_goals_prevented"]
    return k[cols].sort_values("goals_prevented", ascending=False).round(3)


# ---------------------------------------------------------------- 4. playoffs: points or xG?

MEMO_DATE = "2026-10-21"  # last game in the data when the pre-playoff memo was written


def _wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def playoff_games(t: dict) -> pd.DataFrame:
    """One row per MLS playoff game with a winner, plus both teams' regular-season rates."""
    teams, _ = _names(t)
    g = t["games_all"]
    g = g[g.knockout_game.astype(bool) & (g.status == "FullTime")].copy()
    g = g[g.date_time_utc.str[5:7].astype(int) >= 10]  # drops the July-Aug 2020 MLS is Back tournament
    # winner in play, else shootout winner; two-legged first legs that ended level have no winner
    hp, ap = g.home_penalties.fillna(-1), g.away_penalties.fillna(-1)
    g["home_won"] = np.where(g.home_score != g.away_score, g.home_score > g.away_score,
                             np.where(hp != ap, hp > ap, np.nan))
    g["shootout"] = (g.home_score == g.away_score) & (hp != ap)
    g = g.dropna(subset=["home_won"])
    rs = team_seasons(t).set_index(["season_name", "team_id"])
    for side in ("home", "away"):
        r = rs.reindex(list(zip(g.season_name, g[f"{side}_team_id"])))
        g[f"{side}_ppg"] = r.points_pg.to_numpy()
        g[f"{side}_xgd_pg"] = r.xgoal_difference_pg.to_numpy()
        g[f"{side}_team"] = g[f"{side}_team_id"].map(teams)
    g["home_won"] = g.home_won.astype(bool)
    return g.dropna(subset=["home_ppg", "away_ppg"])


def playoff_test(games: pd.DataFrame) -> pd.DataFrame:
    """How often does the team that was better on X in the regular season win the playoff game?"""
    def row(label, mask, better_home):
        d = games[mask & better_home.notna()]
        won = (d.home_won == better_home[d.index].astype(bool))
        k, n = int(won.sum()), len(d)
        lo, hi = _wilson(k, n)
        return dict(predictor=label, games=n, correct=k, win_rate=k / n, ci_low=lo, ci_high=hi)

    pts = (games.home_ppg > games.away_ppg).where(games.home_ppg != games.away_ppg)
    xgd = (games.home_xgd_pg > games.away_xgd_pg).where(games.home_xgd_pg != games.away_xgd_pg)
    allg = pd.Series(True, index=games.index)
    disagree = pts.notna() & xgd.notna() & (pts != xgd)
    no_so = ~games.shootout
    return pd.DataFrame([
        row("Home team", allg, allg),
        row("More regular-season points per game", allg, pts),
        row("Better regular-season xG difference per game", allg, xgd),
        row("Points leader, when points and xG disagree", disagree, pts),
        row("xG leader, when points and xG disagree", disagree, xgd),
        row("More points per game (no shootouts)", no_so, pts),
        row("Better xG difference per game (no shootouts)", no_so, xgd),
    ])


def what_happened(t: dict) -> pd.DataFrame:
    """Nashville after the memo: last regular-season games and playoff games, goals vs xG."""
    teams, _ = _names(t)
    x = t["nsh_game_xg_2026"].merge(t["games_2026"][["game_id", "home_score", "away_score", "knockout_game"]],
                                    on="game_id")
    x = x[x.date_time_utc.str[:10] > MEMO_DATE].sort_values("date_time_utc")
    home = x.home_team_id == NSH
    out = pd.DataFrame({
        "date": x.date_time_utc.str[:10],
        "stage": np.where(x.knockout_game.astype(bool), "Playoffs", "Regular season"),
        "opponent": np.where(home, x.away_team_id, x.home_team_id),
        "venue": np.where(home, "home", "away"),
        "nsh_score": np.where(home, x.home_score, x.away_score),
        "opp_score": np.where(home, x.away_score, x.home_score),
        "nsh_shot_goals": np.where(home, x.home_goals, x.away_goals),
        "opp_shot_goals": np.where(home, x.away_goals, x.home_goals),
        "nsh_xg": np.where(home, x.home_team_xgoals, x.away_team_xgoals),
        "opp_xg": np.where(home, x.away_team_xgoals, x.home_team_xgoals),
    })
    out["opponent_name"] = out.opponent.map(t["teams"].set_index("team_id").team_name)
    out["opponent"] = out.opponent.map(teams)
    return out.round(3).reset_index(drop=True)


def playoff_by_venue(games: pd.DataFrame) -> pd.DataFrame:
    """Home win rate split by which regular-season measure the home team led on (the venue control)."""
    hp, hx = games.home_ppg > games.away_ppg, games.home_xgd_pg > games.away_xgd_pg
    lp, lx = games.home_ppg < games.away_ppg, games.home_xgd_pg < games.away_xgd_pg
    rows = []
    for label, m in [("Home team better on both", hp & hx), ("Home team better on points only", hp & lx),
                     ("Home team better on xG only", lp & hx), ("Home team worse on both", lp & lx)]:
        d = games[m]
        lo, hi = _wilson(int(d.home_won.sum()), len(d))
        rows.append(dict(home_team=label, games=len(d), home_wins=int(d.home_won.sum()),
                         home_win_rate=d.home_won.mean(), ci_low=lo, ci_high=hi))
    return pd.DataFrame(rows)


def _logit(X: np.ndarray, y: np.ndarray, iters: int = 50) -> tuple[np.ndarray, np.ndarray, float]:
    """Logistic regression by Newton-Raphson: coefficients, standard errors, log-likelihood."""
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        H = X.T @ (X * (p * (1 - p))[:, None])
        step = np.linalg.solve(H, X.T @ (y - p))
        b += step
        if np.abs(step).max() < 1e-10:
            break
    p = 1 / (1 + np.exp(-X @ b))
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]))))
    ll = float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
    return b, se, ll


def playoff_model(games: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """P(home team wins) ~ home advantage + points-per-game gap + xG-difference-per-game gap.

    The intercept is the home edge when the two teams were level on both measures. A likelihood-ratio
    test asks whether the two gaps together add anything to venue alone.
    """
    y = games.home_won.astype(float).to_numpy()
    gaps = np.column_stack([games.home_ppg - games.away_ppg, games.home_xgd_pg - games.away_xgd_pg])
    X = np.column_stack([np.ones(len(y)), gaps])
    b, se, ll = _logit(X, y)
    b0, _, ll0 = _logit(X[:, :1], y)
    assert abs(1 / (1 + math.exp(-b0[0])) - y.mean()) < 1e-9  # home-only model must reproduce the raw rate
    lr = 2 * (ll - ll0)
    z = b / se
    p = [math.erfc(abs(v) / math.sqrt(2)) for v in z]
    terms = ["Home advantage (intercept)", "Points per game gap (home - away)", "xG difference per game gap (home - away)"]
    table = pd.DataFrame({"term": terms, "coef": b, "se": se, "ci_low": b - 1.96 * se, "ci_high": b + 1.96 * se,
                          "odds_ratio": np.exp(b), "p_value": p})
    summary = {"games": int(len(y)), "home_win_prob_level": float(1 / (1 + math.exp(-b[0]))),
               "lr_stat": float(lr), "lr_p": float(math.exp(-lr / 2)),  # chi-square with 2 df
               "gap_correlation": float(np.corrcoef(gaps.T)[0, 1])}
    return table, summary
