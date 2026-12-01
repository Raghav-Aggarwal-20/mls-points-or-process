"""Self-contained interactive dashboard -> docs/index.html (served by GitHub Pages).

Reads only output/*.csv, output/key_numbers.json and data/sofascore_manual.csv. Plotly.js is
inlined, so the page makes no external requests. Text and tables are filled in here in Python;
charts are drawn in the browser from the embedded JSON so they can follow light/dark mode.
"""
from __future__ import annotations

import html
import shutil
import re
import json

import pandas as pd
import plotly.offline

from src.analysis import MEMO_DATE
from src.fetch import DATA, ROOT

OUT = ROOT / "output"
DOCS = ROOT / "docs"
SOFASCORE = DATA / "sofascore_manual.csv"
REPO = "https://github.com/Raghav-Aggarwal-20/mls-points-or-process"
SITE = "https://raghav-aggarwal-20.github.io/mls-points-or-process/"
DESC = ("Nashville SC's 2026 MLS season decomposed into chance quality, finishing and goalkeeping, "
        "and a test of whether points or xG predicts MLS playoff games since 2013.")


def _pct(x: float) -> str:
    return f"{x:.0%}"


def _signed(x: float, dp: int = 1) -> str:
    return f"{x:+.{dp}f}"


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _load() -> dict:
    return {
        "key": json.loads((OUT / "key_numbers.json").read_text()),
        "team": pd.read_csv(OUT / "team_2026.csv"),
        "parts": pd.read_csv(OUT / "nashville_gd_decomposition.csv"),
        "rtab": pd.read_csv(OUT / "persistence_summary.csv"),
        "sens": pd.read_csv(OUT / "persistence_sensitivity.csv"),
        "proj": pd.read_csv(OUT / "projection.csv"),
        "players": pd.read_csv(OUT / "players_2026.csv"),
        "hist": pd.read_csv(OUT / "spotlight_player_history.csv"),
        "keepers": pd.read_csv(OUT / "keepers_2026.csv"),
        "ptest": pd.read_csv(OUT / "playoff_test.csv"),
        "games": pd.read_csv(OUT / "playoff_games.csv"),
        "venue": pd.read_csv(OUT / "playoff_by_venue.csv"),
        "after": pd.read_csv(OUT / "nashville_after_memo.csv"),
        "sofa": pd.read_csv(SOFASCORE) if SOFASCORE.exists() else None,
    }


# ------------------------------------------------------------------ chart payload

SHORT = {
    "Player xG per 90 (control)": "Player xG per 90",
    "Player finishing (goals - xG)": "Player finishing (G − xG)",
    "Keeper goals prevented per 90": "Keeper goals prevented /90",
    "Team xG difference per game (control)": "Team xG difference /game",
    "Team finishing per game": "Team finishing /game",
    "Team opponent-shooting per game": "Team opponent shooting /game",
    "Team goalkeeping per game": "Team goalkeeping /game",
}


def _after_table(d: dict) -> str:
    a = d["after"]
    body = "".join(
        f"<tr><th>{r.date[5:]} · {html.escape(r.stage)}</th><td>{'vs' if r.venue == 'home' else '@'} "
        f"{html.escape(r.opponent)}</td><td>{r.nsh_score}-{r.opp_score}</td><td>{r.nsh_xg:.2f}</td>"
        f"<td>{r.opp_xg:.2f}</td></tr>" for r in a.itertuples())
    tot = a.groupby("stage", sort=False)[["nsh_shot_goals", "opp_shot_goals", "nsh_xg", "opp_xg"]].sum()
    lines = "".join(
        f"<li><b>{html.escape(st)}:</b> {r.nsh_shot_goals:.0f} goals from {r.nsh_xg:.1f} xG; conceded "
        f"{r.opp_shot_goals:.0f} from {r.opp_xg:.1f} xG (shot goals; own goals excluded).</li>"
        for st, r in tot.iterrows())
    return ("<table><thead><tr><th>Date</th><th>Opponent</th><th>Score</th><th>xG</th><th>Opp xG</th></tr>"
            f"</thead><tbody>{body}</tbody></table><ul class='notes takeaways'>{lines}</ul>")


def _payload(d: dict) -> dict:
    team, parts, players, keepers = d["team"], d["parts"], d["players"], d["keepers"]
    n = team[team.is_nashville].iloc[0]
    p = players[(players.goals > 0) | (players.xgoals >= 1)].sort_values("goals")
    k = keepers[keepers.minutes_played >= 900]
    return {
        "waterfall": {
            "labels": ["xG difference", "Finishing", "Opponent shooting", "Goalkeeping", "Goal difference"],
            "values": parts.goals.round(1).tolist() + [float(n.goal_difference)],
            "types": parts.type.tolist() + ["total"],
            "shares": parts.share_of_gd.tolist() + [1.0],
        },
        "league": {c: team[c].tolist() for c in
                   ["team", "team_name", "points", "xpoints", "goal_difference", "xgoal_difference", "finishing",
                    "opp_shooting", "goalkeeping", "rank_points_minus_xpoints", "goals_for", "xgoals_for",
                    "goals_against", "xgoals_against"]},
        "games": {"season": d["games"].season_name.tolist(), "won": d["games"].home_won.tolist(),
                  "hp": d["games"].home_ppg.tolist(), "ap": d["games"].away_ppg.tolist(),
                  "hx": d["games"].home_xgd_pg.tolist(), "ax": d["games"].away_xgd_pg.tolist()},
        "persistence": {
            "metric": [SHORT.get(m, m) for m in d["rtab"].metric],
            "control": d["rtab"].metric.str.contains("control").tolist(),
            **{c: d["rtab"][c].tolist() for c in ["r", "ci_low", "ci_high", "n_pairs"]},
        },
        "sensitivity": {c: d["sens"][c].tolist() for c in ["metric", "filter", "n_pairs", "r"]},
        "players": {c: p[c].tolist() for c in
                    ["player", "minutes_played", "shots", "goals", "pen_goals", "np_goals", "xgoals", "np_xg",
                     "g_minus_xg", "prior_seasons", "prior_g_minus_xg"]},
        "history": {name: {c: g[c].tolist() for c in ["season_name", "goals", "xgoals", "g_minus_xg", "shots"]}
                    for name, g in d["hist"].groupby("player")},
        "scenarios": {"label": ["Evenly matched", "Home side +0.5 xG difference", "Away side +0.5 xG difference"],
                      "prob": [d["key"]["playoffs"]["model"][k] for k in
                               ("home_win_prob_level", "home_win_prob_xg_gap_0_5", "home_win_prob_xg_gap_minus_0_5")]},
        "keepers": {c: k[c].tolist() for c in
                    ["keeper", "team", "is_nashville", "minutes_played", "shots_faced", "goals_conceded",
                     "xgoals_gk_faced", "goals_prevented", "gp_p90"]},
    }


def _clean_nan(x):
    """NaN is not valid JSON; send it to the browser as null."""
    if isinstance(x, dict):
        return {k: _clean_nan(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_clean_nan(v) for v in x]
    if isinstance(x, float) and x != x:
        return None
    return x


# ------------------------------------------------------------------ HTML pieces

def _kpis(d: dict) -> str:
    k = d["key"]
    sch = d["keepers"][d["keepers"].keeper == k["keeper"]["name"]].iloc[0]
    n = d["team"][d["team"].is_nashville].iloc[0]
    tiles = [
        (f"+{k['goal_difference']}", "goal difference",
         f"xG difference only {_signed(k['xg_difference'])}"),
        (_pct(1 - k["conversion_share"]), "of it from chance quality",
         f"{_pct(k['conversion_share'])} from finishing, misses and saves"),
        (f"{k['points']}", f"points, {_ordinal(int(n.rank_points))} in MLS",
         f"{k['xpoints']} expected points, {_ordinal(k['rank_xpoints'])}"),
        (f"{_signed(sch.goals_prevented)}", f"{k['keeper']['name']} goals prevented",
         f"{_ordinal(k['keeper']['rank'])} among MLS keepers"),
        (_pct(k["playoffs"]["home_win_rate"]), "of MLS playoff games won at home",
         f"{k['playoffs']['games']} games, {k['playoffs']['seasons']}"),
    ]
    return "\n".join(
        f'<div class="kpi"><div class="kpi-v">{html.escape(v)}</div><div class="kpi-l">{html.escape(l)}</div>'
        f'<div class="kpi-s">{html.escape(s)}</div></div>' for v, l, s in tiles)


def _answer(d: dict) -> str:
    k, parts, team, after = d["key"], d["parts"], d["team"], d["after"]
    g = parts.set_index(parts.component.str.split(":").str[0]).goals
    n = team[team.is_nashville].iloc[0]
    po, pk = after[after.stage == "Playoffs"], k["playoffs"]
    seasons = d["rtab"].seasons.iloc[0].replace("-", "–")
    first = "finished first on points" if int(n.rank_points) == 1 else f"finished {_ordinal(int(n.rank_points))} on points"
    scores = " and ".join(f"{r.nsh_score}-{r.opp_score}" for r in po.itertuples())
    return (
        f"<p>Nashville {first} with <b>{k['points']}</b> from <b>{k['xpoints']}</b> expected points. Only "
        f"<b>{_pct(1 - k['conversion_share'])}</b> of their <b>+{k['goal_difference']}</b> goal difference came "
        f"from chance quality ({_signed(g['xG difference (chance creation - chance conceded)'])} xG difference); "
        f"the rest came from finishing ({_signed(g['Finishing'])}), opponents missing or misplacing shots "
        f"({_signed(g['Opponent shooting'])}) and goalkeeping ({_signed(g['Goalkeeping'])}, of which "
        f"{k['keeper']['name'].split()[-1]} {_signed(k['keeper']['goals_prevented'])}). Across MLS {seasons}, "
        f"finishing above xG has not carried into the next season (r = {k['r_player_finishing']:.2f}) and "
        f"shot-stopping only weakly (r = {k['r_keeper_gp90']:.2f}).</p>"
        f"<p>In <b>{pk['games']}</b> MLS playoff games since {pk['seasons'][:4]}, the home team won "
        f"<b>{_pct(pk['home_win_rate'])}</b>. The team with more regular-season points won {_pct(pk['points_win_rate'])} "
        f"and the team with the better xG difference {_pct(pk['xg_win_rate'])}, but the points edge is mostly "
        "venue: the better-placed team hosts. A logistic model with venue and both gaps puts venue first and xG "
        f"second: a home edge of 0.5 xG difference per game lifts the home win rate from "
        f"{_pct(pk['model']['home_win_prob_level'])} to {_pct(pk['model']['home_win_prob_xg_gap_0_5'])} "
        f"(p = {pk['model']['xg_coef_p']:.3f}), and once xG is known the points gap adds nothing "
        f"(p = {pk['model']['points_coef_p']:.2f}).</p>"
        f"<p>Then the playoffs: Nashville out-created {po.opponent_name.iloc[0]} "
        f"<b>{po.nsh_xg.sum():.1f}</b> to <b>{po.opp_xg.sum():.1f}</b> in xG across {len(po)} games and lost "
        f"{scores}.</p>")


def _projection_table(d: dict) -> str:
    rows = []
    label = {"Actual 2026 results": "Actual 2026", "Pure xG (all conversion luck)": "Pure xG",
             "Projected (regressed by year-to-year r)": "Projected (regressed)"}
    for _, r in d["proj"].iterrows():
        cls = ' class="hl"' if r.scenario.startswith("Projected") else ""
        rows.append(f"<tr{cls}><th>{label.get(r.scenario, r.scenario)}</th><td>{r.gf_per_game:.2f}</td>"
                    f"<td>{r.ga_per_game:.2f}</td><td>{r.gd_per_game:+.2f}</td><td>{_pct(r.p_win_90)}</td>"
                    f"<td>{_pct(r.p_draw_90)}</td><td>{_pct(r.p_loss_90)}</td></tr>")
    return ("<table><thead><tr><th>Per game</th><th>GF</th><th>GA</th><th>GD</th><th>Win</th><th>Draw</th>"
            "<th>Loss</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>" + _playoff_takeaways(d))


def _playoff_takeaways(d: dict) -> str:
    team, proj = d["team"], d["proj"].set_index("scenario")
    n = team[team.is_nashville].iloc[0]
    best = team.sort_values("xgoal_difference_pg", ascending=False).iloc[0]
    ga_proj = proj.loc["Projected (regressed by year-to-year r)", "ga_per_game"]
    names = {"VAN": "Vancouver"}
    lines = [
        f"<b>Defence:</b> the structure is real ({_ordinal(int(n.rank_xgoals_against))} in xG against), but "
        f"goals against should be closer to 1.2 to 1.3 per game (projected {ga_proj:.2f}) than the "
        f"{n.goals_against_pg:.2f} so far.",
        f"<b>Against {names.get(best.team, best.team)}</b> ({best.xgoal_difference_pg:+.2f} xG difference per "
        "game), Nashville would not be favourites on chance quality.",
        "<b>Single games are short samples.</b> Variance can still help, but planning should not assume it.",
    ]
    return "<ul class='notes takeaways'>" + "".join(f"<li>{x}</li>" for x in lines) + "</ul>"


def _sofa_games_note(v, k: dict) -> str:
    g = float(v["Nashville SC", "matches"])
    if g == k["games"]:
        return ""
    return f", covering {g:.0f} games{' including playoffs' if g > k['games'] else ''} (ASA: {k['games']} regular-season games)"


def _sofascore(d: dict) -> str:
    s = d["sofa"]
    if s is None:
        return "<p class='muted'>No Sofascore file provided.</p>"
    v = s.set_index(["entity", "metric"]).value
    k, pl, team = d["key"], d["players"].set_index("player"), d["team"]
    n = team[team.is_nashville].iloc[0]
    sch = k["keeper"]

    def f(x, dp=2):
        return f"{x:.0f}" if float(x).is_integer() else f"{x:.{dp}f}"

    rows = [
        ("Schwake goals prevented", f"+{sch['goals_prevented']:.1f}", "+" + f(v["Brian Schwake", "goals_prevented"])),
        ("Surridge xG", f"{pl.loc['Sam Surridge', 'xgoals']:.1f}", f(v["Sam Surridge", "xg"])),
        ("Surridge xGOT (xG + placement)", "–", f(v["Sam Surridge", "xgot"])),
        ("Mukhtar xG", f"{pl.loc['Hany Mukhtar', 'xgoals']:.1f}", f(v["Hany Mukhtar", "xg"])),
        ("Mukhtar xGOT (xG + placement)", "–", f(v["Hany Mukhtar", "xgot"])),
        ("Nashville xG per game", f"{n.xgoals_for_pg:.2f}", f(v["Nashville SC", "xg_per_game"])),
        ("Schwake goals conceded", f"{sch['goals_conceded']}", f(v["Brian Schwake", "goals_conceded"])),
    ]
    extra = [
        ("Average rating: Schwake / Mukhtar / Surridge",
         f"{f(v['Brian Schwake', 'avg_sofascore_rating'])} / {f(v['Hany Mukhtar', 'avg_sofascore_rating'])} / "
         f"{f(v['Sam Surridge', 'avg_sofascore_rating'])}"),
        ("Schwake saves / save rate", f"{f(v['Brian Schwake', 'saves'])} / {f(v['Brian Schwake', 'save_pct'])}%"),
        ("Penalties conceded / given away",
         f"{f(v['Nashville SC', 'penalty_goals_conceded'])} / {f(v['Nashville SC', 'penalties_committed'])}"),
        ("Errors leading to shot / goal",
         f"{f(v['Nashville SC', 'errors_leading_to_shot'])} / {f(v['Nashville SC', 'errors_leading_to_goal'])}"),
        ("Woodwork hit", f(v["Nashville SC", "hit_woodwork"])),
    ]
    cmp_rows = "".join(f"<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    ext = "".join(f"<div class='mini'><div class='mini-v'>{b}</div><div class='mini-l'>{a}</div></div>"
                  for a, b in extra)
    sur_g, sur_xgot = v["Sam Surridge", "goals"], v["Sam Surridge", "xgot"]
    muk_g, muk_xgot = v["Hany Mukhtar", "goals"], v["Hany Mukhtar", "xgot"]
    takeaways = [
        f"<b>Errors:</b> {f(v['Nashville SC', 'errors_leading_to_shot'])} Nashville errors led to shots and "
        f"{f(v['Nashville SC', 'errors_leading_to_goal'])} to a goal. That rate is unlikely to last.",
        f"<b>Penalties:</b> opponents scored {f(v['Nashville SC', 'penalty_goals_conceded'])} of the "
        f"{f(v['Nashville SC', 'penalties_committed'])} penalties Nashville gave away, the least repeatable part of a "
        "keeper's record.",
        f"<b>Surridge:</b> {f(sur_g)} goals against {f(sur_xgot)} xGOT. His goals come from shot placement, "
        "not keeper mistakes.",
        f"<b>Mukhtar:</b> {f(muk_g)} goals against {f(muk_xgot)} xGOT, about {muk_g - muk_xgot:+.1f} above "
        "what his placement explains, the part most likely to even out.",
        f"<b>Schwake:</b> saved {f(v['Brian Schwake', 'saves_inside_box'])} shots from inside the box and conceded "
        f"{f(v['Brian Schwake', 'conceded_inside_box'])} there, and his {f(v['Brian Schwake', 'avg_sofascore_rating'])} "
        "average rating is above both strikers'.",
    ]
    tk = "".join(f"<li>{t}</li>" for t in takeaways)
    return (f"<table class='cmp'><thead><tr><th></th><th>ASA</th><th>Sofascore</th></tr></thead>"
            f"<tbody>{cmp_rows}</tbody></table><ul class='notes takeaways'>{tk}</ul>"
            f"<div class='minis'>{ext}</div>"
            f"<p class='muted'>Hand-entered from Sofascore on {html.escape(str(s.captured.max()))}"
            f"{_sofa_games_note(v, k)}. Context only: "
            "none of these figures enters any calculation. Goals conceded differ because Sofascore includes the "
            "playoffs and own goals, while ASA counts regular-season shot goals.</p>")


# ------------------------------------------------------------------ page

CSS = """
:root{color-scheme:light;--bg:#f9f9f7;--surface:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--muted:#898781;
--grid:#e1e0d9;--axis:#c3c2b7;--border:rgba(11,11,11,.10);--blue:#2a78d6;--orange:#eb6834;--context:#c3c2b7;
--hl:rgba(42,120,214,.08)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#0d0d0d;
--surface:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--muted:#898781;--grid:#2c2c2a;--axis:#383835;
--border:rgba(255,255,255,.10);--blue:#3987e5;--orange:#d95926;--context:#52514e;--hl:rgba(57,135,229,.14)}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#0d0d0d;--surface:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;
--muted:#898781;--grid:#2c2c2a;--axis:#383835;--border:rgba(255,255,255,.10);--blue:#3987e5;--orange:#d95926;
--context:#52514e;--hl:rgba(57,135,229,.14)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:28px 16px 48px}
header h1{font-size:28px;line-height:1.2;margin:0 0 6px}
.sub{color:var(--ink2);margin:0 0 18px}
.q{color:var(--ink2);font-style:italic;margin:0 0 10px}
.answer p{margin:0 0 10px;max-width:780px}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:22px 0 8px}
.kpi,.card{background:var(--surface);border:1px solid var(--border);border-radius:12px}
.kpi{padding:14px 14px 12px}
.kpi-v{font-size:26px;font-weight:700;line-height:1.15}
.kpi-l{font-size:13px;font-weight:600;margin-top:4px}
.kpi-s{font-size:12px;color:var(--muted);margin-top:2px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.card{padding:18px 18px 10px;margin-top:16px;min-width:0}
.card h2{font-size:17px;margin:0 0 2px}
.card .lede{color:var(--ink2);font-size:13.5px;margin:0 0 8px}
.chart{width:100%;height:380px}
.seg{display:inline-flex;border:1px solid var(--border);border-radius:8px;overflow:hidden;margin:4px 0 6px}
.seg button{background:none;border:0;padding:5px 12px;font:inherit;font-size:13px;color:var(--ink2);cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--hl);color:var(--ink);font-weight:600}
table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums;margin:6px 0 10px}
th,td{text-align:right;padding:7px 8px;border-bottom:1px solid var(--grid)}
th:first-child{text-align:left;font-weight:500}
thead th{color:var(--muted);font-weight:600;font-size:12.5px}
tr.hl{background:var(--hl)}
.ctx{border-left:3px solid var(--muted)}
.tag{display:inline-block;font-size:11.5px;font-weight:600;letter-spacing:.02em;color:var(--muted);
border:1px solid var(--border);border-radius:999px;padding:1px 9px;margin-left:8px;vertical-align:2px}
.minis{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:10px;margin:6px 0 10px}
.mini{border:1px solid var(--border);border-radius:10px;padding:10px}
.mini-v{font-size:19px;font-weight:700}.mini-l{font-size:12px;color:var(--muted)}
.muted{color:var(--muted);font-size:13px}
.notes{color:var(--ink2);font-size:13.5px}
.notes li{margin:0 0 6px}
.takeaways{padding-left:18px;margin:4px 0 10px}

.pick{font-size:13px;color:var(--ink2);display:inline-flex;gap:8px;align-items:center}
.pick select{font:inherit;font-size:14px;padding:5px 8px;border:1px solid var(--border);border-radius:8px;background:var(--surface);color:var(--ink)}
.grid2.inner{gap:8px}.grid2.inner .chart{min-width:0}
footer{margin-top:28px;color:var(--muted);font-size:13px;border-top:1px solid var(--grid);padding-top:14px}
a{color:var(--blue)}
@media (max-width:900px){.kpis{grid-template-columns:repeat(2,1fr)}.grid2{grid-template-columns:1fr}.kpi:last-child{grid-column:span 2}}
@media (max-width:520px){header h1{font-size:23px}.chart{height:340px}th,td{padding:6px 4px;font-size:13px}}
"""

JS = r"""
const D = JSON.parse(document.getElementById('data').textContent);
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const CFG = {displayModeBar:false, responsive:true};
const f1 = x => (x>=0?'+':'') + x.toFixed(1), f2 = x => (x>=0?'+':'') + x.toFixed(2);
const state = {persist:'r', keep:'total', team:'NSH', era:'all'};
const ord = n => n+((n%100>=11&&n%100<=13)?'th':({1:'st',2:'nd',3:'rd'}[n%10]||'th'));

function base(extra){
  const ink=css('--ink2'), grid=css('--grid'), axis=css('--axis');
  const ax = {gridcolor:grid, linecolor:axis, zerolinecolor:axis, tickfont:{color:css('--muted'),size:11},
              title:{font:{color:ink,size:12}}, automargin:true};
  return Object.assign({paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:'rgba(0,0,0,0)',
    font:{family:'system-ui,-apple-system,Segoe UI,sans-serif', color:css('--ink'), size:12},
    margin:{l:10,r:10,t:10,b:10}, showlegend:false,
    hoverlabel:{bgcolor:css('--surface'), bordercolor:css('--axis'), font:{color:css('--ink')}},
    xaxis:Object.assign({},ax), yaxis:Object.assign({},ax)}, extra||{});
}

function waterfall(){
  const w=D.waterfall, blue=css('--blue'), orange=css('--orange'), ink=css('--ink2');
  let run=0; const bases=[], ys=[];
  w.values.forEach((v,i)=>{ if(w.types[i]==='total'){bases.push(0);ys.push(v);} else {bases.push(run);ys.push(v);run+=v;} });
  const colors=w.types.map(t=>t==='repeatable'?blue:t==='conversion'?orange:ink);
  const text=w.values.map((v,i)=> (w.types[i]==='total'?'+'+v.toFixed(0):f1(v)));
  Plotly.react('c-waterfall',[{type:'bar',x:w.labels,y:ys,base:bases,marker:{color:colors},
    text:text,textposition:'outside',textfont:{color:css('--ink'),size:13},cliponaxis:false,
    customdata:w.shares.map(s=>Math.round(s*100)+'%'),
    hovertemplate:'<b>%{x}</b><br>%{text} goals<br>%{customdata} of goal difference<extra></extra>'}],
    base({yaxis:Object.assign(base().yaxis,{title:{text:'Goals'},range:[0,Math.max(...w.values)*1.15]}),
          xaxis:Object.assign(base().xaxis,{tickfont:{color:css('--ink2'),size:12}}), bargap:.35}),CFG);
}

function league(){
  const L=D.league, idx=[...Array(L.team.length).keys()];
  const sel=idx.filter(i=>L.team[i]===state.team), oth=idx.filter(i=>L.team[i]!==state.team);
  const pick=(ids,k)=>ids.map(i=>L[k][i]);
  const cd=ids=>ids.map(i=>[L.team_name[i],L.points[i],L.xpoints[i].toFixed(1),f1(L.points[i]-L.xpoints[i]),L.team[i]]);
  const ht='<b>%{customdata[0]}</b><br>%{customdata[1]} points · %{customdata[2]} expected<br>%{customdata[3]} against expectation<br>Click to load<extra></extra>';
  const all=L.points.concat(L.xpoints), lo=Math.min(...all)-4, hi=Math.max(...all)+4;
  Plotly.react('c-league',[
    {x:[lo,hi],y:[lo,hi],mode:'lines',line:{color:css('--axis'),width:1},hoverinfo:'skip'},
    {x:pick(oth,'xpoints'),y:pick(oth,'points'),mode:'markers',marker:{size:10,color:css('--context')},customdata:cd(oth),hovertemplate:ht},
    {x:pick(sel,'xpoints'),y:pick(sel,'points'),mode:'markers+text',text:pick(sel,'team'),textposition:'middle left',
     textfont:{size:12,color:css('--ink')},marker:{size:16,color:css('--blue'),line:{color:css('--surface'),width:2}},customdata:cd(sel),hovertemplate:ht}],
    base({xaxis:Object.assign(base().xaxis,{title:{text:'Expected points'},range:[lo,hi]}),
          yaxis:Object.assign(base().yaxis,{title:{text:'Points'},range:[lo,hi]}),
          annotations:[{x:hi,y:hi,xanchor:'right',yanchor:'top',text:'points = expected',showarrow:false,font:{size:10,color:css('--muted')}}]}),CFG);
}

function teamPanel(){
  const L=D.league, i=L.team.indexOf(state.team);
  if(i<0) return;
  const sel=document.getElementById('team-sel'); if(sel) sel.value=state.team;
  const line=document.getElementById('team-line');
  if(line) line.textContent=`${L.team_name[i]}: ${L.points[i]} points from ${L.xpoints[i].toFixed(1)} expected (${f1(L.points[i]-L.xpoints[i])}, ${ord(L.rank_points_minus_xpoints[i])} in MLS against expectation). Of a ${f1(L.goal_difference[i]).replace('.0','')} goal difference, ${f1(L.xgoal_difference[i])} came from chance quality and ${f1(L.finishing[i]+L.opp_shooting[i]+L.goalkeeping[i])} from conversion.`;
  const labels=['xG difference','Finishing','Opponent shooting','Goalkeeping','Goal difference'];
  const vals=[L.xgoal_difference[i],L.finishing[i],L.opp_shooting[i],L.goalkeeping[i],L.goal_difference[i]];
  let run=0; const bases=[], ys=[];
  vals.forEach((v,k)=>{ if(k===4){bases.push(0);ys.push(v);} else {bases.push(run);ys.push(v);run+=v;} });
  const col=[css('--blue'),css('--orange'),css('--orange'),css('--orange'),css('--ink2')];
  const ext=[0,...bases,...bases.map((b,k)=>b+ys[k])], lo=Math.min(...ext), hi=Math.max(...ext), pad=(hi-lo)*.15||1;
  Plotly.react('c-team',[{type:'bar',x:labels,y:ys,base:bases,marker:{color:col},text:vals.map((v,k)=>k===4?f1(v).replace('.0',''):f1(v)),
    textposition:'outside',textfont:{color:css('--ink'),size:12},cliponaxis:false,
    hovertemplate:'<b>%{x}</b><br>%{text} goals<extra></extra>'}],
    base({bargap:.3,yaxis:Object.assign(base().yaxis,{title:{text:'Goals'},range:[lo-(lo<0?pad:0),hi+pad]}),
          xaxis:Object.assign(base().xaxis,{tickfont:{color:css('--ink2'),size:11}})}),CFG);
}
function setTeam(t){ state.team=t; league(); teamPanel(); }

function persistence(){
  const el='c-persist';
  if(state.persist==='r'){
    const P=D.persistence, m=P.metric.slice().reverse(), r=P.r.slice().reverse(), lo=P.ci_low.slice().reverse(),
          hi=P.ci_high.slice().reverse(), ctl=P.control.slice().reverse(), np=P.n_pairs.slice().reverse();
    const col=ctl.map(c=>c?css('--blue'):css('--orange'));
    Plotly.react(el,[{x:r,y:m,mode:'markers',marker:{size:11,color:col},
      error_x:{type:'data',symmetric:false,array:hi.map((h,i)=>h-r[i]),arrayminus:lo.map((l,i)=>r[i]-l),
               color:css('--ink2'),thickness:1.5,width:0},
      customdata:m.map((_,i)=>[lo[i].toFixed(2),hi[i].toFixed(2),np[i]]),
      hovertemplate:'<b>%{y}</b><br>r = %{x:.2f} (95% CI %{customdata[0]} to %{customdata[1]})<br>%{customdata[2]} season pairs<extra></extra>'}],
      base({xaxis:Object.assign(base().xaxis,{title:{text:'Correlation, season N vs N+1'},range:[-.15,1],zeroline:true}),
            yaxis:Object.assign(base().yaxis,{tickfont:{color:css('--ink2'),size:12}})}),CFG);
  } else {
    const S=D.sensitivity, groups=[...new Set(S.metric)], traces=groups.map((g,gi)=>{
      const ids=S.metric.map((m,i)=>m===g?i:-1).filter(i=>i>=0);
      return {x:ids.map(i=>S.filter[i].replace(' both seasons','').replace('>= ','').replace(' shots','+ shots').replace(' minutes','+ min')),y:ids.map(i=>S.r[i]),type:'bar',
        name:g,marker:{color:gi?css('--orange'):css('--context')},customdata:ids.map(i=>S.n_pairs[i]),
        hovertemplate:'<b>'+g+'</b><br>%{x}: r = %{y:.2f} (%{customdata} pairs)<extra></extra>'};});
    Plotly.react(el,traces,base({margin:{l:10,r:10,t:40,b:10},showlegend:true,legend:{orientation:'h',x:0,y:1.0,yanchor:'bottom',font:{color:css('--ink2')}},
      yaxis:Object.assign(base().yaxis,{title:{text:'r, season N vs N+1'},range:[-.1,.4]}),
      xaxis:Object.assign(base().xaxis,{tickfont:{color:css('--ink2'),size:11}}),bargap:.3}),CFG);
  }
}

function players(){
  const P=D.players, cd=P.player.map((_,i)=>[P.minutes_played[i],P.shots[i],P.goals[i],P.xgoals[i].toFixed(1),
    f1(P.g_minus_xg[i]),P.pen_goals[i],P.np_xg[i].toFixed(1),
    P.prior_seasons[i]?(f1(P.prior_g_minus_xg[i])+' over '+P.prior_seasons[i]+' prior MLS seasons'):'no prior MLS seasons']);
  const ht='<b>%{y}</b><br>%{customdata[2]} goals from %{customdata[3]} xG (%{customdata[4]})<br>'+
           'Penalty goals %{customdata[5]} · non-penalty xG %{customdata[6]}<br>%{customdata[0]} min · %{customdata[1]} shots'+
           '<br>Career finishing: %{customdata[7]}<extra></extra>';
  Plotly.react('c-players',[
    {type:'bar',orientation:'h',y:P.player,x:P.np_goals,name:'Non-penalty goals',marker:{color:css('--blue')},customdata:cd,hovertemplate:ht},
    {type:'bar',orientation:'h',y:P.player,x:P.pen_goals,name:'Penalty goals',marker:{color:css('--context')},customdata:cd,hovertemplate:ht},
    {type:'scatter',mode:'markers',y:P.player,x:P.xgoals,name:'xG',marker:{symbol:'line-ns',size:16,
      line:{width:3,color:css('--ink')}},customdata:cd,hovertemplate:ht}],
    base({barmode:'stack',margin:{l:10,r:10,t:40,b:10},showlegend:true,legend:{orientation:'h',x:0,y:1.0,yanchor:'bottom',font:{color:css('--ink2')}},bargap:.35,
          height:Math.max(340,P.player.length*28+80),
          xaxis:Object.assign(base().xaxis,{title:{text:'Goals (bar) and xG (tick)'}}),
          yaxis:Object.assign(base().yaxis,{tickfont:{color:css('--ink2'),size:12}})}),CFG);
}

function history(){
  const H=D.history, names=Object.keys(H), cols=[css('--blue'),css('--orange')];
  const traces=names.map((nm,i)=>({x:H[nm].season_name,y:H[nm].g_minus_xg,mode:'lines+markers',name:nm,
    line:{color:cols[i%2],width:2},marker:{size:9,color:cols[i%2],line:{color:css('--surface'),width:2}},
    customdata:H[nm].goals.map((g,j)=>[g,H[nm].xgoals[j].toFixed(1),H[nm].shots[j]]),
    hovertemplate:'<b>'+nm+' %{x}</b><br>%{customdata[0]} goals from %{customdata[1]} xG (%{y:+.1f})<br>%{customdata[2]} shots<extra></extra>'}));
  Plotly.react('c-history',traces,base({margin:{l:10,r:10,t:40,b:10},showlegend:true,legend:{orientation:'h',x:0,y:1.0,yanchor:'bottom',font:{color:css('--ink2')}},
    xaxis:Object.assign(base().xaxis,{dtick:1,title:{text:'Season'}}),
    yaxis:Object.assign(base().yaxis,{title:{text:'Goals minus xG'},zeroline:true,zerolinewidth:1.5})}),CFG);
}

function keepers(){
  const K=D.keepers, per=state.keep==='p90', v=per?K.gp_p90:K.goals_prevented;
  const ids=[...v.keys()].sort((a,b)=>v[a]-v[b]);
  const y=ids.map(i=>K.keeper[i]+' ('+K.team[i]+')'), x=ids.map(i=>v[i]);
  const col=ids.map(i=>K.is_nashville[i]?css('--blue'):css('--context'));
  const cd=ids.map(i=>[K.minutes_played[i],K.shots_faced[i],K.goals_conceded[i],K.xgoals_gk_faced[i].toFixed(1),
                       f1(K.goals_prevented[i]),f2(K.gp_p90[i])]);
  Plotly.react('c-keepers',[{type:'bar',orientation:'h',y:y,x:x,marker:{color:col},customdata:cd,
    hovertemplate:'<b>%{y}</b><br>%{customdata[2]} conceded on %{customdata[3]} keeper xG faced<br>'+
      'Goals prevented %{customdata[4]} (%{customdata[5]} per 90)<br>%{customdata[0]} min · %{customdata[1]} shots on target faced<extra></extra>'}],
    base({height:Math.max(420,ids.length*19+70),bargap:.25,
      xaxis:Object.assign(base().xaxis,{title:{text:per?'Goals prevented per 90':'Goals prevented'},zeroline:true}),
      yaxis:Object.assign(base().yaxis,{tickfont:{size:10.5,color:css('--ink2')}})}),CFG);
}

function eraRows(era){
  const G=D.games, idx=[...Array(G.season.length).keys()].filter(i=>era==='all'||(era==='pre'?G.season[i]<=2022:G.season[i]>=2023));
  const g=idx.map(i=>({won:G.won[i],hp:G.hp[i],ap:G.ap[i],hx:G.hx[i],ax:G.ax[i]}));
  const wilson=(k,n)=>{ if(!n) return [0,0]; const z=1.96,p=k/n,d=1+z*z/n,c=(p+z*z/(2*n))/d,h=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return [c-h,c+h]; };
  const row=(label,kind,set,ok)=>{ const k=set.filter(ok).length,n=set.length,[lo,hi]=wilson(k,n); return {label,kind,n,k,rate:n?k/n:0,lo,hi}; };
  return [
    row('Home team','home',g,r=>r.won),
    row('Team with more points per game','points',g.filter(r=>r.hp!==r.ap),r=>r.won===(r.hp>r.ap)),
    row('Team with better xG difference','xg',g.filter(r=>r.hx!==r.ax),r=>r.won===(r.hx>r.ax)),
    row('Home team, better on both','venue',g.filter(r=>r.hp>r.ap&&r.hx>r.ax),r=>r.won),
    row('Home team, better on points only','venue',g.filter(r=>r.hp>r.ap&&r.hx<r.ax),r=>r.won),
    row('Home team, better on xG only','venue',g.filter(r=>r.hp<r.ap&&r.hx>r.ax),r=>r.won),
    row('Home team, worse on both','venue',g.filter(r=>r.hp<r.ap&&r.hx<r.ax),r=>r.won),
  ];
}
function playoff(){
  const R=eraRows(state.era).slice().reverse(), pct=v=>Math.round(v*100)+'%';
  const line=document.getElementById('era-line'), top=eraRows(state.era);
  if(line) line.textContent=`In ${top[0].n} games, the home team won ${pct(top[0].rate)}, the team with more points ${pct(top[1].rate)} and the team with the better xG difference ${pct(top[2].rate)}.`;
  const col=R.map(r=>r.kind==='points'?css('--orange'):r.kind==='xg'?css('--blue'):css('--ink2'));
  Plotly.react('c-playoff',[{x:R.map(r=>r.rate),y:R.map(r=>r.label),mode:'markers',marker:{size:12,color:col},
    error_x:{type:'data',symmetric:false,array:R.map(r=>r.hi-r.rate),arrayminus:R.map(r=>r.rate-r.lo),color:css('--ink2'),thickness:1.5,width:0},
    customdata:R.map(r=>[Math.round(r.lo*100),Math.round(r.hi*100),r.n,r.k]),
    hovertemplate:'<b>%{y}</b><br>won %{customdata[3]} of %{customdata[2]} (%{x:.0%})<br>95% interval %{customdata[0]}–%{customdata[1]}%<extra></extra>'}],
    base({xaxis:Object.assign(base().xaxis,{title:{text:'Share of playoff games won'},tickformat:'.0%',range:[.2,1]}),
          yaxis:Object.assign(base().yaxis,{tickfont:{color:css('--ink2'),size:12}}),
          shapes:[{type:'line',x0:.5,x1:.5,yref:'paper',y0:0,y1:1,line:{color:css('--axis'),width:1}},
                  {type:'line',xref:'paper',x0:0,x1:1,y0:3.5,y1:3.5,line:{color:css('--grid'),width:1}}]}),CFG);
}
function scenarios(){
  const S=D.scenarios, y=S.label.slice().reverse(), x=S.prob.slice().reverse();
  const col=y.map(l=>l.startsWith('Evenly')?css('--ink2'):css('--blue'));
  Plotly.react('c-scen',[{type:'bar',orientation:'h',x:x,y:y,marker:{color:col},text:x.map(v=>Math.round(v*100)+'%'),
    textposition:'outside',textfont:{color:css('--ink'),size:13},cliponaxis:false,
    hovertemplate:'<b>%{y}</b><br>home team wins %{x:.0%}<extra></extra>'}],
    base({height:230,bargap:.4,xaxis:Object.assign(base().xaxis,{range:[0,1.08],tickformat:'.0%',title:{text:'Chance the home team wins'}}),
          yaxis:Object.assign(base().yaxis,{tickfont:{color:css('--ink2'),size:12}}),
          shapes:[{type:'line',x0:.5,x1:.5,yref:'paper',y0:0,y1:1,line:{color:css('--axis'),width:1}}]}),CFG);
}
function drawAll(){scenarios();waterfall();league();teamPanel();persistence();players();history();keepers();playoff();}
document.querySelectorAll('.seg').forEach(seg=>seg.addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b) return;
  seg.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));
  state[seg.dataset.key]=b.dataset.val; ({persist:persistence,keep:keepers,era:playoff})[seg.dataset.key]();
}));
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change',drawAll);
(()=>{ const sel=document.getElementById('team-sel'), L=D.league;
  [...L.team.keys()].sort((a,b)=>L.team_name[a].localeCompare(L.team_name[b])).forEach(i=>sel.add(new Option(L.team_name[i],L.team[i])));
  sel.addEventListener('change',()=>setTeam(sel.value)); })();
drawAll();
document.getElementById('c-league').on('plotly_click',ev=>{ const p=ev.points&&ev.points[0]; if(p&&p.customdata) setTeam(p.customdata[4]); });
"""


def build() -> None:
    d = _load()
    k = d["key"]
    payload = json.dumps(_clean_nan(_payload(d)), separators=(",", ":"), allow_nan=False)
    plotly_js = plotly.offline.get_plotlyjs()
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Points or Process</title>
<meta name="description" content="{DESC}">
<meta property="og:title" content="Points or process? Nashville SC 2026 and the MLS playoffs">
<meta property="og:description" content="{DESC}">
<meta property="og:image" content="{SITE}preview.png">
<meta property="og:url" content="{SITE}">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>
<script>{plotly_js}</script>
</head><body><div class="wrap">
<header>
<h1>Points or process? Nashville SC 2026 and the MLS playoffs</h1>
<p class="sub">MLS 2026: full regular season ({k['games']} games) and playoff games through {d['after'].date.max()}. Source: American Soccer Analysis.</p>
<p class="q">The question: how much of a record-setting regular season comes from chance quality, and in the MLS playoffs, is the regular-season table or the underlying xG the better guide?</p>
<div class="answer">{_answer(d)}</div>
</header>
<section class="kpis">{_kpis(d)}</section>

<div class="card"><h2>Where the +{k['goal_difference']} goal difference comes from</h2>
<p class="lede"><span style="color:var(--blue);font-weight:600">Blue</span> is chance quality (xG difference). <span style="color:var(--orange);font-weight:600">Orange</span> is conversion: what happened to those chances. Hover for detail.</p>
<div id="c-waterfall" class="chart"></div></div>

<div class="card"><h2>Does it repeat?</h2>
<p class="lede">Correlation between one season and the next, MLS {d['rtab'].seasons.iloc[0].replace('-', '–')}, with 95% confidence intervals. Blue rows are controls that measure chance quality.</p>
<div class="seg" data-key="persist" role="group" aria-label="Persistence view"><button data-val="r" aria-pressed="true">All metrics</button><button data-val="sens" aria-pressed="false">Sensitivity to filters</button></div>
<div id="c-persist" class="chart"></div></div>

<div class="card" id="explore"><h2>Explore any team</h2>
<p class="lede">Every MLS team in 2026: points against expected points. Teams above the line took more points than their chances suggest. Pick a team or click a dot.</p>
<label class="pick">Team <select id="team-sel" aria-label="Team"></select></label>
<p class="lede" id="team-line" style="margin-top:10px"></p>
<div class="grid2 inner"><div id="c-league" class="chart"></div><div id="c-team" class="chart"></div></div>
<p class="muted">Right: the selected team's goal difference split into xG difference (blue) and conversion: finishing, opponent shooting and goalkeeping (orange).</p></div>

<div class="grid2">
<div class="card"><h2>Nashville scorers: goals vs xG</h2>
<p class="lede">Bars are goals (penalties in gray), the tick is xG. Hover for career finishing.</p>
<div id="c-players" class="chart" style="height:auto"></div></div>
<div class="card"><h2>Finishing by season: Surridge and Mukhtar</h2>
<p class="lede">Goals minus xG each MLS season. Above zero one year rarely predicts above zero the next.</p>
<div id="c-history" class="chart"></div></div>
</div>

<div class="card"><h2>Goalkeepers: goals prevented, MLS 2026</h2>
<p class="lede">Keeper xG faced (shots on target, by placement) minus goals conceded. Keepers with 900+ minutes.</p>
<div class="seg" data-key="keep" role="group" aria-label="Keeper measure"><button data-val="total" aria-pressed="true">Season total</button><button data-val="p90" aria-pressed="false">Per 90 minutes</button></div>
<div id="c-keepers" class="chart" style="height:auto"></div></div>

<div class="card"><h2>Points or xG: who wins MLS playoff games?</h2>
<p class="lede">Top: how often each team wins. Bottom: the home team's win rate, split by which regular-season measure it led on. MLS playoff games {k['playoffs']['seasons']} with a winner (shootouts count).</p>
<div class="seg" data-key="era" role="group" aria-label="Playoff era"><button data-val="all" aria-pressed="true">All years</button><button data-val="pre" aria-pressed="false">2013–2022</button><button data-val="bo3" aria-pressed="false">Best-of-three era, 2023–2026</button></div>
<p class="lede" id="era-line"></p>
<div id="c-playoff" class="chart" style="height:400px"></div>
<p class="muted">The team with more points usually hosts, so its edge is mostly home advantage. Games in the same series are not independent, so intervals are slightly too narrow.</p>
<h2 style="margin-top:18px">What moves a home team's chances</h2>
<p class="lede">Two evenly matched teams: the home side wins <b>{_pct(k['playoffs']['model']['home_win_prob_level'])}</b>. Give the home side an edge of 0.5 xG difference per game and it wins <b>{_pct(k['playoffs']['model']['home_win_prob_xg_gap_0_5'])}</b>; give that edge to the away side and the home win chance falls to <b>{_pct(k['playoffs']['model']['home_win_prob_xg_gap_minus_0_5'])}</b>. The same edge in points per game has no reliable effect once xG is known (p = {k['playoffs']['model']['points_coef_p']:.2f}, against {k['playoffs']['model']['xg_coef_p']:.3f} for xG).</p>
<div id="c-scen" class="chart" style="height:230px"></div>
<p class="muted">Logistic model of {k['playoffs']['games']} playoff games: home win ~ venue + points-per-game gap + xG-difference-per-game gap. An edge of 0.5 per game is large but realistic; the typical gap is about 0.3.</p></div>

<div class="grid2">
<div class="card"><h2>What the regular season implied</h2>
<p class="lede">Full-season per-game rates and the chance of winning a 90-minute game against an average opponent (independent Poisson).</p>
{_projection_table(d)}
<p class="muted">Projected keeps each conversion term only in proportion to its year-to-year r. Excludes home advantage and extra time.</p></div>
<div class="card"><h2>What happened next</h2>
<p class="lede">Nashville's games after the original pre-playoff memo ({MEMO_DATE}): score and xG.</p>
{_after_table(d)}</div>
</div>

<div class="card ctx"><h2>Second opinion: Sofascore <span class="tag">CONTEXT ONLY</span></h2>
<p class="lede">A second data provider, to check the main figures.</p>
{_sofascore(d)}</div>

<div class="card"><h2>Method and caveats</h2><ul class="notes">
<li><b>Decomposition:</b> goal difference = xG difference + finishing (goals − xG) + opponent shooting (opponent xG − keeper xG faced) + goalkeeping (keeper xG faced − goals conceded). Own goals are excluded by ASA.</li>
<li><b>Persistence:</b> season N vs N+1, MLS {d['rtab'].seasons.iloc[0].replace('-', '–')}. Players 900+ minutes and 20+ shots in both seasons; keepers 1,500+ minutes. Year-to-year r includes roster turnover.</li>
<li><b>Opponent shooting</b> includes blocked shots, so part of it may be Nashville defending.</li>
<li><b>Playoff test:</b> regular-season points and xG difference per game for both teams in every MLS playoff game since {k['playoffs']['seasons'][:4]}; the July–August 2020 MLS is Back tournament is excluded; two-legged first legs that ended level have no winner and are dropped.</li>
</ul></div>

<footer>Analysis by Raghav Aggarwal · <a href="https://github.com/Raghav-Aggarwal-20">GitHub</a> ·
<a href="https://www.linkedin.com/in/raghav-aggarwal-a4b5721bb">LinkedIn</a> · <a href="{REPO}">Code and data</a></footer>
</div>
<script id="data" type="application/json">{payload}</script>
<script>{JS}</script>
</body></html>"""
    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(page)
    (DOCS / ".nojekyll").write_text("")
    shutil.copyfile(OUT / "04_playoff_predictors.png", DOCS / "preview.png")  # link-preview image


if __name__ == "__main__":
    build()
