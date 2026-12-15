# 2026-12-15 weekly review

Read-only scheduled run (FB regular season over, playoff round 1 = week 15; BB matchup 9 in progress). Nothing
was changed in any league. Trade deadlines: FB-A Wed 12-16 3:00 PM ET, FB-B Fri 12-18 3:00 AM ET, BB Fri 3-5.

## Grading
- Matchup predictions graded today: 3, all losses.
  - FB-A wk 14 vs team 5: 15% (logged 12-08) -> lost 115.0-125.6 (Brier 0.023). It was 29% by Sunday 12-13.
  - FB-B wk 14 vs team 13: 69% (logged 12-08) -> lost 94.3-111.5 (Brier 0.476). It was 63% by Sunday; Darren
    Waller was OUT with no TE added, and Jordan Love, Bhayshul Tuten and DK Metcalf were on the should-have-started list.
  - BB matchup 8 vs team 4: 53% (logged 12-07) -> lost 4-5 (Brier 0.281). The model had it at 92% on 12-08 with a
    7-2 live lead, so the lead fell apart.
  - BB matchup 9 vs team 6 (logged 12-14 at 64%) is still in progress: live 4-5, model 80% today.
- Running Brier (journal, graded matchups): FB-A 0.244 (n=4), FB-B 0.267 (n=4), BB 0.292 (n=4), overall 0.268
  (n=12). Was 0.271 last week; this week's three averaged 0.260. Still slightly worse than a coin flip (0.25).
  Compare track_record: FB-A 0.216 (84 matchups), FB-B 0.218 (84), BB none reported.
- Season-odds grading (FB regular season over): both football teams made the playoffs.
  - FB-A playoffs logged 66.8 / 34.8 / 34.6 / 34.3% -> made it as seed 6 at 6-8 on the points tiebreak
    (Brier 0.349, n=4). The 12-08 "6-8 = 22.4%" branch came in.
  - FB-B playoffs logged 98.7 / 99.9 / 99.9 / 100% -> made it as seed 4 (Brier 0.000, n=4).
- Past recommendations (from 12-08): none made.
  - FB-B trades with team 9 (Henry for McBride; Tuten+Smith for Higgins+McBride): skipped; all three players still
    rostered. The Sunday 12-13 call to replace Darren Waller (OUT) with a free-agent TE was not taken either (Waller
    still rostered); the team lost wk 14 by 17.2.
  - FB-A: hold (no move recommended). Sunday lineup: DK Metcalf is the only player on the should-have-started list;
    the started lineup equalled the best lineup by projection (115.0), so the optional Metcalf-over-Douglas swap
    was the right side of a coin flip. Moves: +Caleb Douglas/-Antonio Williams, +Jaylen Wright/-Devin Singletary,
    +Justin Tucker/-Chris Boswell.
  - BB trades (Randle for VanVleet+Gillespie with team 2; Lopez+Morant for Maxey with team 5): skipped. Brook Lopez
    was dropped for Grayson Allen on 12-14 and Danny Wolf added. Title 27.4 -> 23.2 after the matchup 8 loss.
- Lessons:
  1. A 7-2 live lead in BB with most of the week left is not 92%: the matchup finished 4-5. Discount early-week
     live leads, especially in the volume categories (PTS, REB, AST, 3PM) where the opponent had more games left.
  2. A known OUT starter with no backup (FB-B TE) cost a playoff-seeding game. Treat "add a replacement before
     lock" calls as high priority in the notification, not just in the entry.
  3. Sunday odds were again closer than Tuesday for FB-B (63 vs 69, lost) and FB-A (29 vs 15, lost): now 3-2 for
     Sunday over the last weeks. Keep logging both.

## FB-A (objective: title odds, playoffs clinched)
- Standing: 6-8, seed 6 (made it on points). Playoffs 100% (clinched; was 34.3% on 12-08). Title 4.4% (stress
  3.7-5.8; trade_analyzer baseline). Change since 12-08: playoffs +65.7 pts, title +3.2 pts (1.2 -> 4.4).
- This week (playoff round 1): at team 7 (seed 3, 9-5), projected 114.8-136.0, win about 25% (normal model, SD 22
  a side). Best lineup: Ward; Bijan Robinson, Croskey-Merritt; Pickens, Metcalf; McBride; Hockenson FLEX;
  Seahawks D/ST; Justin Tucker (2.4).
- Track record: Brier 0.216 over 84 matchups. Favorites at 50-60% won 64% (timid); 70-80% won 65%; 80%+ won 9/9.
  Lineups: 13.7 pts/wk left on the bench, gap to the best projected lineup 0.0, 0 losses a projection lineup would
  have won.
- Flags: DK Metcalf flagged "volume without TDs" (buy-low; 26% target share last 3). Lamar Jackson's snap share is
  falling (bench). Kicker is weak: Jason Sanders (NYJ, trending) for Tank Dell is +1.2 pts/wk, a $1-2 stream.
- Recommendations (small; both under +1.0 worst case, pick at most one, deadline Wed 3 PM ET):
  1. Trade with team 10: give Bijan Robinson + Trey McBride; get Kenneth Walker III + Bhayshul Tuten | title +0.7 ..
     +1.0 pts (trade_analyzer, all 5 stress tests) | low | Wrong if Tuten's role (32% of points from TDs, was
     QUESTIONABLE last week) slips or Hockenson at TE is a bigger drop than projected. Lineup +3.1 / +4.0 / +1.6 in
     wks 15-17. Team 10 is the top seed and gains +2.1 .. +3.5 title (counted in our number).
  2. Trade with team 15: give George Pickens + T.J. Hockenson + Cam Skattebo; get Trevor Lawrence + Christian Watson
     + Woody Marks | title +0.5 .. +1.2 pts (all 5 stress tests) | low | Wrong if Lawrence (QUESTIONABLE) misses
     time or Watson's 18.2 season average regresses to his 14.9 projection. Partner is eliminated (no rival boost).
- Decisions taken: three waiver swaps (above); no trades.

## FB-B (objective: title odds, playoffs clinched)
- Standing: 8-6, seed 4 (no bye). Playoffs 100%. Title 18.4% (stress 16.6-18.5; trade_analyzer baseline, which
  assumes a free-agent TE replaces Waller). Change since 12-08: title +5.9 pts (12.5 -> 18.4), partly a change of
  source (last week's number came from season_outlook, which now only shows lineups).
- This week (playoff round 1): vs team 9 (seed 5, 8-6), projected 120.0-102.1, win about 74% (SD 20 a side).
  Darren Waller (TE) is in that projection at 4.6.
- Track record: Brier 0.218 over 84. Favorites at 50-60% won 45% (treat as coin flips); 60-70% won 72%.
  Lineups: gap to the best projected lineup 1.1/wk, 1 loss a projection lineup would have won.
- Flags: TE is the hole (Waller OUT last week, projects 4.6-5.3). If no trade, add Cade Otton (TB, 451k adds on
  Sleeper) before Sunday and drop Waller or DeVonta Smith (bench), not a starter. Derrick Henry 39% of points from
  TDs. Travis Etienne Jr. "volume without TDs".
- Recommendations (pick one; both fix TE, deadline Fri 3 AM ET):
  1. Trade with team 8: give Matthew Golden + DeVonta Smith; get Brock Bowers + DJ Moore | title +1.8 .. +3.6 pts
     (trade_analyzer, all 5 stress tests) | medium | Wrong if Bowers (9 games played) is limited, or Golden's
     15.4 wk-15 projection matters more than wks 16-17 (lineup -0.9 in wk 15, then +3.0 and +2.6). Partner is
     eliminated and it looks good to them in the app (they get 29.4 season avg, give 24.7).
  2. Trade with team 9: give Bhayshul Tuten; get Trey McBride | title +1.6 .. +5.4 pts (all 5 stress tests) |
     medium | Wrong if Tuten's 17.4 wk-15 projection is the real number and Etienne (46% snaps) can't replace him.
     Lineup +2.0 / +1.5 / +3.6 in wks 15-17. Team 9 is this week's opponent (their title -0.5 .. +1.1), so expect
     a no; third week running that McBride is the target.
- Decisions taken: +Justin Tucker / -Chris Boswell; Waller not replaced; 12-08 trades not made.

## BB (objective: title odds, playoffs over 90%)
- Standing: 5-3, seed 3. Playoffs 92.8% (stress 81.1-92.8), title 23.2% (13.8-28.1). Bye 42.8%.
  Change since 12-08: playoffs -4.0 pts (96.8 -> 92.8), title -4.2 pts (27.4 -> 23.2), after the 4-5 loss in
  matchup 8. Weakest stress test: "injured players don't return" (Luka Doncic; title 13.8%).
- This week (matchup 9): vs team 6 (2-5-1), live 4-5, model 80%. Projected to lead REB, PTS, BLK, 3PM, STL
  (toss-up); trailing FT%, AST, TO (toss-up). Next: team 7 (70%), team 5 (61%).
- Track record: 5-3 (categories 5-4, 7-2, 6-3, 5-4, 3-6, 1-8, 7-2, 4-5). Category win rate: PTS 75%, STL 62%,
  TO 38%. Rank: PTS 3, STL 3; weakest TO 8, BLK 7, AST 7.
- Recommendations (pick one):
  1. Trade with team 4: give Ace Bailey + Julius Randle; get Scottie Barnes | title +1.9 .. +4.8 pts
     (trade_analyzer, all 5 stress tests) | medium | Wrong if Barnes' recent surge (rater 12.7 last 15 vs 7.5 season)
     fades or the REB/FT% losses (-5.0 / -6.4 pts of category win %) outweigh TO +6.0, AST +5.2, BLK +3.8, STL +3.5.
     Frees a roster spot (best lineup by rater -4.8 before refilling it). Team 4 is a playoff rival (seed 6;
     playoffs +0.2 .. +3.4); it looks good to them in the app (they get 12.8 rater, give 7.5).
  2. Trade with team 2: give Julius Randle; get Fred VanVleet + Collin Gillespie (drop Danny Wolf) | title +1.0 ..
     +3.1 pts (all 5 stress tests) | low-medium | Wrong if either DAY_TO_DAY guard misses time or REB -18.6 pts of
     category win % costs more than TO +13.9, AST +10.6, STL +10.4. Repeat of 12-08 with a smaller gain.
  - Stream, not a recommendation: Josh Hart (waivers) for Jaylen Wells, +3.2% weekly win (STL, AST, TO).
- Decisions taken: Brook Lopez dropped for Grayson Allen, Danny Wolf added (12-14); 12-08 trades not made.
