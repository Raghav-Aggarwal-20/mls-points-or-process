# Points or process? Nashville SC 2026 and the MLS playoffs

**The question:** Nashville SC won the 2026 Supporters' Shield with 77 points, then went out of the playoffs in Round One. How much of that regular season came from chance quality, and in the MLS playoffs, is the regular-season table or the underlying xG the better guide to who wins?

**The answer:**
- **The season.** Nashville took 77 points from 54.3 expected points, the biggest gap in MLS. Only 29% of their +44 goal difference came from chance quality (+12.8 xG difference). The rest came from finishing (+8.0), opponents missing or misplacing shots (+8.2) and goalkeeping (+15.0, of which Brian Schwake +13.8). Across MLS 2013-2026, finishing above xG has not carried into the next season (r = 0.05), and shot-stopping only weakly (r = 0.20).
- **The playoffs.** In 246 MLS playoff games since 2013, the home team won 70%. The team with more regular-season points won 60% and the team with the better xG difference 54%, but the points edge is mostly venue, because the better-placed team hosts. A logistic model with venue and both gaps shows the order that matters: venue first, then xG. A home xG-difference edge of 0.5 per game lifts the home win rate from 70% to 80% (p = 0.003); once xG is in the model, the points gap adds nothing (p = 0.38).
- **The series.** Nashville out-created FC Cincinnati 3.3 to 1.2 in xG across two games and lost both 0-1.

**Interactive dashboard:** [raghav-aggarwal-20.github.io/mls-points-or-process](https://raghav-aggarwal-20.github.io/mls-points-or-process/) (opens for anyone)  
**Also on Claude (sign-in required):** [the same explorer](https://claude.ai/artifact/7x88hmr3qTw66yR1JtUiZP), where every figure links to the file it came from

*Full 2026 regular season (34 games) and playoff games through 2026-11-28. Source: American Soccer Analysis.*

![Goal difference waterfall](output/01_goal_difference_waterfall.png)

## Key numbers

| | Nashville 2026 | MLS rank |
|---|---|---|
| Points / expected points | 77 / 54.3 (+22.7) | 1st / 7th |
| Goals for / xG for | 68 / 60.0 | 3rd / 10th |
| Goals against / xG against | 24 / 47.3 | 1st / 3rd |
| xG difference per game | +0.38 | 6th (Vancouver +0.93) |
| Schwake goals prevented | 24 conceded on 37.8 keeper xG faced = +13.8 | 2nd (Matt Turner, New England, +15.6) |

Schwake's +13.8 is his own figure; team goalkeeping (+15.0) also includes Joe Willis's +1.2. Goals are shot goals as counted by ASA, so own goals (3 for, 1 against) are excluded; the official table (71 scored, 25 conceded) differs by exactly those.

## Part 1: where the season came from

### Does it repeat?

![Year-to-year persistence](output/02_does_it_repeat.png)

| Season N vs season N+1, MLS 2013-2026 | r | 95% CI | Pairs |
|---|---|---|---|
| Player xG per 90 (control) | 0.80 | 0.78 to 0.82 | 1,158 |
| Player finishing (goals minus xG) | 0.05 | -0.01 to 0.11 | 1,158 |
| Keeper goals prevented per 90 | 0.20 | 0.06 to 0.33 | 195 |
| Team xG difference per game (control) | 0.43 | 0.34 to 0.52 | 315 |
| Team finishing per game | 0.10 | -0.01 to 0.21 | 315 |
| Team opponent shooting per game | 0.09 | -0.02 to 0.20 | 315 |

Creating chances repeats; converting them does not. The finishing result holds under stricter filters (r between 0.02 and 0.14 from 20 to 80 shots in both seasons). Keeper r falls to 0.05 for keepers with 2,500+ minutes, so 0.20 is the generous figure.

### Three players to check

- **Sam Surridge:** 21 goals from 20.1 xG. Three are penalties, so his non-penalty line is 18 from 17.7, right at expectation. His value is volume: 0.73 xG per 90, the highest on the team. Over his previous three MLS seasons he finished 1.0 goal below xG on 184 shots, including 24 goals from 26.8 xG in 2025.
- **Hany Mukhtar:** 17 goals from 15.0 xG with no penalties, +2.0. He has a modest track record: +3.7 over six prior seasons on about 590 shots, roughly +0.6 per 100 shots, with swings from +4.2 (2021) to -4.1 (2024).
- **Brian Schwake:** +13.8 goals prevented, 2nd in MLS, in his first season as Nashville's starter and with no prior MLS season in ASA's data. The sample is 119 shots on target. Keepers this far above average usually land much closer to average the following season.

<!-- sofascore:start -->
## Second opinion: Sofascore

*Context from Sofascore's MLS 2026 pages, read manually on 2026-11-30 (`data/sofascore_manual.csv`). These figures do not enter any calculation.* *Sofascore figures cover 36 games (Sofascore's count includes playoff games); ASA figures cover 34 regular-season games, so side-by-side numbers are not like for like.*

- **Two models agree on Schwake.** ASA has him at +13.8 goals prevented over the regular season; Sofascore at +11.55 over 35 matches including the playoffs. Different models, same verdict. Sofascore's average rating has him at 7.43, ahead of Mukhtar (7.26) and Surridge (7.05).
- **Where he stops shots.** He saved 65 shots from inside the box and conceded 22 there (75% saved), and saved 28 from outside it.
- **Penalties.** Opponents scored 2 of the 5 penalties Nashville gave away. Penalty saves and misses are the least repeatable part of a keeper's record: a handful of kicks, mostly decided by a guess.
- **Errors.** Nashville made 21 errors that led to a shot and 1 that led to a goal. Conceding that rarely from errors is not something to plan on repeating.
- **Surridge: 21 goals vs 22.06 xGOT.** xGOT (expected goals on target) adds shot placement to xG. His 18.10 xG becomes 22.06 once placement is counted, so placement explains all of his finishing (-1.1 beyond it). His goals come from where he puts the ball, not from keeper mistakes.
- **Mukhtar: 17 goals vs 15.58 xGOT,** about +1.4 beyond placement (his placement adds only +0.2 to 15.36 xG). Goals above xGOT are shots keepers should have saved, the part most likely to even out.
- **Woodwork.** Nashville hit the post or bar 18 times. xG already counts those chances, and they went in the books as misses, so the finishing term (goals minus xG) already reflects them.

Where the two sources differ, it is mostly scope:

- **Goals conceded:** Sofascore has Schwake on 27, over 35 matches including the playoffs and counting own goals; ASA has 24 shot goals over the regular season.
- **Minutes:** Sofascore 3150, exactly 90 x his 35 starts; ASA 3339 for the regular season, including stoppage time.
<!-- sofascore:end -->

## Part 2: points or xG in the playoffs?

![Playoff predictors](output/04_playoff_predictors.png)

| In MLS playoff games, 2013-2026 | Games | Won | 95% CI |
|---|---|---|---|
| Home team | 246 | 70% | 64% to 75% |
| Team with more regular-season points per game | 228 | 60% | 53% to 66% |
| Team with better regular-season xG difference per game | 246 | 54% | 48% to 60% |
| Points leader, when points and xG disagree | 91 | 59% | 49% to 69% |

Points look like the better guide until venue is held fixed. Higher seeds host, so the points leader is usually the home team:

| Home team was... | Games | Home win rate |
|---|---|---|
| Better on both points and xG | 100 | 69% |
| Better on points only | 68 | 72% |
| Better on xG only | 23 | 78% |
| Worse on both | 37 | 65% |

Home teams win about seven in ten whichever measure they lead on. That table only uses which team was ahead, so a logistic model uses how far ahead, with venue built in:

![Playoff scenarios](output/05_playoff_scenarios.png)

**What moves a home team's chances.** Two evenly matched teams: the home side wins 70%. Give the home side an edge of 0.5 xG difference per game and it wins 80%; give that edge to the away side and the home win chance falls to 57%. The same edge in points per game has no reliable effect once xG is known (p = 0.38, against 0.003 for xG). An edge of 0.5 is large but realistic: the typical gap between two playoff teams is about 0.3.

The signal comes mainly from the best-of-three era: for 2023-2026 the two gaps add to venue with p = 0.009, for 2013-2022 with p = 0.20. Why the earlier era shows less is not settled here; the smaller sample is one reason.

<details>
<summary>Model details</summary>

| P(home team wins), 246 games | Coefficient (log-odds) | 95% CI | p |
|---|---|---|---|
| Home advantage, teams level on both | 0.84 (home wins 70%) | 0.54 to 1.13 | <0.001 |
| Points per game gap | -0.46 | -1.47 to 0.56 | 0.38 |
| xG difference per game gap | 1.13 (odds x3.1 per 1.0) | 0.39 to 1.88 | 0.003 |

Together the two gaps add to venue alone (likelihood-ratio p = 0.008). The two gaps correlate at 0.38.
</details>

## Part 3: what happened next

The original version of this analysis was written on 2026-10-21, before the last four regular-season games. It said the conversion terms were unlikely to last and that knockout games are short samples.

| After 2026-10-21 | Nashville goals / xG | Conceded / opponent xG |
|---|---|---|
| Last 4 regular-season games | 5 / 8.3 | 2 / 5.5 |
| Playoffs vs FC Cincinnati (2 games) | 0 / 3.3 | 1 / 1.2 |

Shot goals only, so Cincinnati's Game 1 winner, a 6th-minute Nashville own goal, is not in these columns. The finishing cooled as expected. The defence and goalkeeping held through the regular season and in the playoffs, but Nashville scored no goals from 3.3 xG across two games. That is the short-sample risk in a knockout round: the better side on chance quality lost both games.

## Method

1. **Decomposition.** Goal difference = xG difference + finishing + opponent shooting + goalkeeping, an exact identity built from two xG measures. ASA's pre-shot xG values every shot by location and situation; its keeper xG faced values only shots on target, by placement. Opponent xG minus keeper xG faced is chance quality opponents lost to misses, blocks and poor placement. Keeper xG faced minus goals conceded is the keepers' contribution.
2. **Persistence.** Each measure is correlated between consecutive regular seasons, 2013 to 2026. Players: 900+ minutes and 20+ shots in both seasons. Keepers: 1,500+ minutes. 95% intervals use the Fisher z-transform.
3. **Playoff test.** For every MLS playoff game since 2013, both teams' regular-season points and xG difference per game. A game's winner is the team that won in play, or the shootout. The July-August 2020 MLS is Back tournament is excluded, and two-legged first legs that ended level have no winner. Intervals are Wilson 95% intervals. The model is a logistic regression of a home win on an intercept, the points-per-game gap and the xG-difference-per-game gap (Newton-Raphson, with a self-check that the venue-only model reproduces the raw home win rate).
4. **Projection.** Each conversion term is multiplied by its r and added back to xG; win, draw and loss probabilities use independent Poisson goals against an average opponent. Full-season figures are in the dashboard.

## Data and checks

- **American Soccer Analysis** via [`itscalledsoccer`](https://github.com/American-Soccer-Analysis/itscalledsoccer-python) 2.3.0, cached as parquet in `data/` with pull times in `data/pull_log.json`.
- **mlssoccer.com** final standings (read 2026-11-30) for the record check.
- **Sofascore** figures were read manually into `data/sofascore_manual.csv` and are used for context only.
- **Sanity checks** run before any output is built and stop the pipeline on failure. They confirm the record (23W 8D 3L, 77 points, 71 scored, 25 conceded) against mlssoccer.com, reconcile own goals, check that player goals sum to team goals, and check that keeper goals conceded match team goals against in all 346 MLS team-seasons since 2013.

## Caveats

- **Correlated games.** Games in the same playoff series are not independent, so the playoff intervals and p-values are somewhat optimistic.
- **Venue includes seeding.** The home team is usually the higher seed, so the home-advantage term also absorbs anything about being the higher seed that the two gaps miss.
- **Small sample.** The "better on xG only" group has 23 games, and the 2013-2022 model alone is not significant.
- **Blocked shots.** Opponent shooting includes blocked shots, so part of the +8.2 may be Nashville defending rather than opponent error.
- **Roster turnover.** Year-to-year r includes roster turnover and may understate persistence for a settled squad.
- **Model differences.** Different providers' xG models differ; see the Sofascore section.

<details>
<summary>Reproduce the analysis</summary>

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.run
```

One command runs the sanity checks and rebuilds every table in `output/`, the charts and the dashboard from cached ASA data.
</details>

---

Analysis by Raghav Aggarwal · [GitHub](https://github.com/Raghav-Aggarwal-20) · [LinkedIn](https://www.linkedin.com/in/raghav-aggarwal-a4b5721bb)
