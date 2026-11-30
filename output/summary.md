# Auto-generated summary (data through 2026-11-08, 34 games)

- Points 77 vs xPoints 54.3 (rank 7 on xPoints)
- Goal difference +44 vs xG difference +12.8; 71% of GD from conversion terms
  - xG difference (chance creation - chance conceded): +12.8
  - Finishing: goals scored above xG: +8.0
  - Opponent shooting: opp. xG that never became on-target danger: +8.2
  - Goalkeeping: goals prevented on shots on target: +15.0

## Persistence (year N vs N+1)

| level   | metric                                |   n_pairs |     r |   ci_low |   ci_high | seasons   |
|:--------|:--------------------------------------|----------:|------:|---------:|----------:|:----------|
| player  | Player xG per 90 (control)            |      1158 | 0.798 |    0.776 |     0.818 | 2013-2026 |
| player  | Player finishing (goals - xG)         |      1158 | 0.048 |   -0.009 |     0.106 | 2013-2026 |
| keeper  | Keeper goals prevented per 90         |       195 | 0.195 |    0.056 |     0.326 | 2013-2026 |
| team    | Team xG difference per game (control) |       315 | 0.43  |    0.336 |     0.516 | 2013-2026 |
| team    | Team finishing per game               |       315 | 0.105 |   -0.006 |     0.213 | 2013-2026 |
| team    | Team opponent-shooting per game       |       315 | 0.09  |   -0.021 |     0.198 | 2013-2026 |
| team    | Team goalkeeping per game             |       315 | 0.176 |    0.067 |     0.281 | 2013-2026 |

## Projection

| scenario                                |   gf_per_game |   ga_per_game |   gd_per_game |   p_win_90 |   p_draw_90 |   p_loss_90 |
|:----------------------------------------|--------------:|--------------:|--------------:|-----------:|------------:|------------:|
| Actual 2026 results                     |         2     |         0.706 |         1.294 |      0.678 |       0.2   |       0.122 |
| Pure xG (all conversion luck)           |         1.766 |         1.39  |         0.376 |      0.464 |       0.232 |       0.304 |
| Projected (regressed by year-to-year r) |         1.791 |         1.282 |         0.509 |      0.494 |       0.232 |       0.275 |

## Sanity checks

- PASS scoreboard games = 34 (public table: 34)
- PASS scoreboard wins = 23 (public table: 23)
- PASS scoreboard draws = 8 (public table: 8)
- PASS scoreboard losses = 3 (public table: 3)
- PASS scoreboard points = 77 (public table: 77)
- PASS scoreboard goals_for = 71 (public table: 71)
- PASS scoreboard goals_against = 25 (public table: 25)
- PASS ASA team points 77.0 = scoreboard points 77
- PASS ASA team games 34.0 = scoreboard games 34
- PASS own goals implied: 3.0 for, 1.0 against (scoreboard minus ASA shot goals)
- PASS ASA goal difference 44.0 reconciles with scoreboard after own goals
- PASS no Nashville 2026 player with shots split across clubs (0 found)
- PASS sum of player goals 68 = team goals 68.0
- PASS sum of player xG 62.21 within 5% of team xG 60.03 (+3.6%)
- PASS keeper goals conceded = team goals against in all 346 team-seasons (0 mismatches)
- PASS 2026 row in multi-season pull matches single-season pull
- PASS all 9360 player-season rows have a name (0 missing)
- INFO Nashville have played 34 of 34; 0 regular-season games not yet in data

## Sofascore context (manual entry, not used in any calculation)

| entity        | metric                      |   value | unit                    | source                           | captured   |
|:--------------|:----------------------------|--------:|:------------------------|:---------------------------------|:-----------|
| Nashville SC  | matches                     |   30    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | avg_sofascore_rating        |    7.02 | rating                  | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | goals_scored                |   64    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | goals_conceded              |   23    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | xg_per_game                 |    1.67 | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | xgot_per_game               |    1.94 | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | goal_conversion             |   16    | pct                     | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | penalty_goals               |    4    | count (4 of 4)          | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | free_kick_goals             |    2    | count (2 of 19)         | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | goals_inside_box            |   54    | count (54 of 265 shots) | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | goals_outside_box           |    9    | count (9 of 123 shots)  | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | big_chances_per_game        |    2.9  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | big_chances_missed_per_game |    1.6  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | shots_per_game              |   12.9  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | shots_on_target_per_game    |    5.3  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | shots_blocked_per_game      |    3.2  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | hit_woodwork                |   12    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | xa_per_game                 |    1.18 | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | possession                  |   53.9  | pct                     | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | pass_accuracy               |   87    | pct                     | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | clean_sheets                |   14    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | tackles_per_game            |   14.7  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | interceptions_per_game      |    7.7  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | clearances_per_game         |   21.4  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | errors_leading_to_shot      |   20    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | errors_leading_to_goal      |    0    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | penalties_committed         |    4    | count                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | goals_prevented             |    9.96 | goals                   | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | duels_won                   |   50.2  | pct                     | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | distance_per_game           |  101.7  | km                      | Sofascore team stats MLS 2026    | 2026-10-23 |
| Nashville SC  | sprints_per_game            |  117.5  | per_game                | Sofascore team stats MLS 2026    | 2026-10-23 |
| Brian Schwake | avg_sofascore_rating        |    7.39 | rating                  | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | matches_started             |   29    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | minutes                     | 2610    | minutes                 | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | clean_sheets                |   13    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | goals_conceded              |   23    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | xg_conceded                 |   36.16 | goals                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | goals_prevented             |    8.96 | goals                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | saves                       |   77    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | save_pct                    |   77    | pct                     | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | conceded_inside_box         |   19    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | conceded_outside_box        |    4    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | penalties_faced             |    4    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | penalties_saved             |    2    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | high_claims                 |   20    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | crosses_not_claimed         |    0    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | successful_run_outs         |   11    | count (11 of 11)        | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | pass_accuracy               |   73    | pct                     | Sofascore player season MLS 2026 | 2026-10-23 |
| Brian Schwake | long_ball_accuracy          |   40    | pct                     | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | goals                       |   17    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | xg                          |   13.76 | goals                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | xgot                        |   16.79 | goals                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | shots_on_target             |   35    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | assists                     |    1    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | xa                          |    1.92 | assists                 | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | offsides                    |   20    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Sam Surridge  | avg_sofascore_rating        |    7.07 | rating                  | Sofascore top players MLS 2026   | 2026-10-23 |
| Hany Mukhtar  | goals                       |   16    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Hany Mukhtar  | xg                          |   12.98 | goals                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Hany Mukhtar  | xgot                        |   13.78 | goals                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Hany Mukhtar  | shots_on_target             |   40    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Hany Mukhtar  | assists                     |    7    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Hany Mukhtar  | xa                          |    5.06 | assists                 | Sofascore player season MLS 2026 | 2026-10-23 |
| Hany Mukhtar  | corners_taken               |   37    | count                   | Sofascore player season MLS 2026 | 2026-10-23 |
| Hany Mukhtar  | avg_sofascore_rating        |    7.35 | rating                  | Sofascore top players MLS 2026   | 2026-10-23 |
