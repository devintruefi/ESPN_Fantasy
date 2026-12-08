# 2026-12-08 weekly review

Read-only scheduled run (FB week 14 = last regular-season week; BB matchup 8 in progress). Nothing was
changed in any league.

## Grading
- Matchup predictions graded today: 3.
  - FB-A wk 13 vs team 5: 37% (logged 12-01) -> lost 101.1-108.6 (Brier 0.137). It was 47% by Sunday 12-06.
  - FB-B wk 13 vs team 16: 68% (logged 12-01) -> won 115.8-42.4 (Brier 0.102). It was 63% by Sunday.
  - BB matchup 7 vs team 8: 66% (logged 11-30) -> won 7-2 (Brier 0.116).
  - BB matchup 8 vs team 4 (logged 12-07 at 53%) is still in progress: live 7-2, model 92% today.
- Running Brier (journal, graded matchups): FB-A 0.318 (n=3), FB-B 0.197 (n=3), BB 0.296 (n=3),
  overall 0.271 (n=9). Down from 0.347 last week; this week's three averaged 0.118. FB-B is now better than a
  coin flip; FB-A and BB are still dragged by the two 80%+ misses on 11-17.
  Compare track_record: FB-A 0.222 (78 matchups), FB-B 0.221 (78), BB none reported.
- Past recommendations (from 12-01): none made.
  - FB-A trade with team 1 (Pickens+McBride for Caleb Williams+London) and the team 10 alternative: skipped.
    Playoffs 34.6 -> 34.3 after the wk 13 loss. Both deals' value was mostly playoff-odds via wk 14, which is
    now down to one game.
  - FB-B trade with team 1 (Jacobs+Smith for McCaffrey) and the team 9 alternative: skipped. Title 15.5 -> 12.5
    despite the wk 13 win (the rest of the field firmed up). Only roster move: Bengals D/ST -> Buccaneers D/ST.
  - BB trades with team 6 (Morant+Lopez for Bam Adebayo; Zion+Randle for Anthony Davis): skipped. Title
    21.9 -> 27.4 anyway after the 7-2 win. 17 add/drops in the last 3 matchups (streaming).
- Sunday 12-06 lineup calls:
  - FB-A: keep Packers D/ST over Seahawks D/ST -> wrong in hindsight (Seahawks D/ST is on the
    should-have-started list, with DK Metcalf and Tank Dell). The started lineup equalled the best lineup by
    projection (101.1), so it was the right call on the information; the hindsight lineup (109.2) would have
    won by 0.6. The optional Hockenson/Croskey-Merritt FLEX swap: neither is on the miss list.
  - FB-B: keep Burrow unless CLE wind stayed 20+ mph -> Jordan Love is on the should-have-started list, so
    Burrow started and Love was better. Team won by 73, so no cost.
- Lessons:
  1. Last week's "Sunday odds beat Tuesday odds" did not repeat: Tuesday was closer both times this week
     (FB-A 37 vs 47 Sunday, lost; FB-B 68 vs 63 Sunday, won). Two weeks each way; keep logging both.
  2. Wind: the 20+ mph rule (CIN @ CLE, 22 mph) pointed the right way (Love beat Burrow). One data point,
     but unlike plain rain, 20+ mph wind deserves a real downgrade.
  3. D/ST: the matchup pick (Packers vs NO implied 19.0) lost to the better-season unit. Small sample; no change.

## FB-A (objective: playoff odds, under 90%)
- Standing: 6-7, seed 6. Playoffs 34.3% (stress 34.3-37.5), title 1.2% (1.2-2.1).
  Change since 12-01: playoffs -0.3 pts (34.6 -> 34.3), title -0.7 pts, after the wk 13 loss to team 5.
- This week (wk 14, last regular-season week): vs team 5 (8-5) again, win 15%, projected 95.3-124.8, with
  George Pickens and Trey McBride both on bye. 7-7 = in (100%); 6-8 = 22.4% (depends on other results).
- Track record: Brier 0.222 over 78 matchups. Favorites at 50-60% won 65% (timid); at 70-80% only 60%.
  Lineups: avg 14.5 pts/wk on the bench, gap to the best projected lineup 0.0, 0 losses a projection lineup
  would have won.
- Flags: DK Metcalf's snap share keeps falling (89% -> 78%). Devin Singletary is the 3rd most-dropped player
  on Sleeper (330k). Bench: Cam Skattebo OUT, Lamar Jackson IR. Puka Nacua (IR, 24.8 avg in 7 games, 43%
  target share in his last 3) is on waivers: a free playoff-week stash if the team gets in and news says he
  is close; the advisor does not suggest him (0 projection now).
- Recommendations: **hold.** No trade or waiver move changes playoff odds: every find_trades result and the
  trade_analyzer check (McBride+Diggs for Tuten+Olave with team 10) is +0.0 in all 5 stress tests, because the
  analyzer only scores weeks 15-17 and the playoff race is now this one game. Best waiver (Anthony Richardson
  Sr. for Tank Dell) is +0.5 pts/wk, below the bar. Set the best wk 14 lineup Sunday around the two byes.
- Decisions taken: Watson dropped, Antonio Williams and Devin Singletary added, Packers D/ST added
  (Commanders D/ST dropped), Aaron Rodgers dropped.

## FB-B (objective: title odds, playoffs over 90%)
- Standing: 8-5, seed 3. Playoffs 100% (clinched; stress 100-100), title 12.5% (12.5-19.3). Bye 0.0%.
  Change since 12-01: playoffs +0.1 pts, title -3.0 pts (15.5 -> 12.5) despite the wk 13 win.
- This week (wk 14): vs team 13 (5-8), win 69%, projected 109.7-94.4; CeeDee Lamb on bye. Seed only.
- Track record: Brier 0.221 over 78. Favorites at 50-60% won 46% (treat them as coin flips); 60-70% won 71%.
  Lineups: gap to the best projected lineup 1.1/wk, 1 loss a projection lineup would have won (wk 10).
- Flags: TE is position rank 11 (Darren Waller, being dropped widely). Derrick Henry's carries are down
  (18.2 -> 14.3/game), 38% of his points are TDs. DeVonta Smith's target share is 45% over the last 3
  (surplus WR). Bhayshul Tuten QUESTIONABLE.
- Recommendations (pick one; both with team 9, both bring in Trey McBride):
  1. Trade with team 9: give Derrick Henry; get Trey McBride | title +3.4 .. +5.5 pts (trade_analyzer, all 5
     stress tests) | medium | Wrong if Henry's TD-heavy scoring spikes in the playoffs or McBride (ARI) has a
     bad playoff schedule. Fixes the TE hole: playoff-week lineup 117.3 -> 122.9 (wk 15) and 112.6 -> 116.7
     (wks 16-17). Win-win (team 9 title -0.1 .. +0.7), looks fair in the app (14.9 vs 13.1 season avg).
     McBride is on bye in wk 14, so wk 14 loses Henry for nothing; that only touches seeding (no bye possible).
  2. Trade with team 9: give Bhayshul Tuten + DeVonta Smith; get Tee Higgins + Trey McBride | title +2.5 ..
     +4.5 pts (all 5 stress tests) | medium-low | Wrong if Higgins (QUESTIONABLE) misses playoff games or
     Smith's 45% target share holds. Keeps Henry; team 9 gains +0.8 .. +1.2 title.
- Decisions taken: Bengals D/ST dropped for Buccaneers D/ST; 12-01 trades not made.

## BB (objective: title odds, playoffs over 90%)
- Standing: 5-2, seed 4. Playoffs 96.8% (stress 86.3-99.6), title 27.4% (17.3-42.7). Bye 62.8%.
  Change since 12-01: playoffs +5.0 pts (91.8 -> 96.8), title +5.5 pts (21.9 -> 27.4), after the 7-2 win in
  matchup 7. The weakest stress test is now "more randomness" (playoffs 86.3%, title 17.3%); last-15 form is
  the strongest (title 42.7%), a reversal from last week.
- This week (matchup 8): vs team 4 (3-3-1), live 7-2, model 92% (logged 53% on 12-07). Next: team 6 (88%),
  team 7 (67%).
- Track record: 5-2 (categories 5-4, 7-2, 6-3, 5-4, 3-6, 1-8, 7-2). Category ranks: PTS 3, AST 3, FG% 4,
  BLK 4; weakest TO 6, 3PM 6, FT% 6. Matchup odds by category: AST 32%, STL 43%, FT% 44%.
- Recommendations (pick one):
  1. Trade with team 2: give Julius Randle; get Fred VanVleet + Collin Gillespie (drop Kris Murray, a bench
     rotation spot) | title +3.3 .. +6.9 pts (trade_analyzer, all 5 stress tests) | medium | Wrong if Randle's
     recent surge (rater 7.2 last 15 vs 5.6 season) is real, or the REB loss (-7.7 pts of category win %)
     costs more than the 3PM/AST gains (+12.6 / +12.3) and TO (+6.2). Best lineup by rater dips -1.3. Win-win
     (team 2 playoffs +0.8 .. +3.8); looks fair to them in the app (they get 5.6, give 7.3).
  2. Trade with team 5: give Brook Lopez + Ja Morant; get Tyrese Maxey | title +2.7 .. +5.9 pts (all 5 stress
     tests) | low (acceptance) | Wrong if team 5 reads it by the rater (they give 11.4, get 4.0), so expect a
     no. Lineup +6.1 by rater, FT% +7.4, STL +6.7; frees a roster spot. Lopez and Morant were also in last
     week's Bam Adebayo idea.
  - Stream, not a recommendation: Dominick Barlow (FA) for Kris Murray, +4.2% weekly win (FG%, TO, BLK).
- Decisions taken: none of the 12-01 trades; continued streaming (+Kris Murray, +Jaylen Wells).
