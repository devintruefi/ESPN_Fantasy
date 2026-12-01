# 2026-12-01 weekly review

Read-only scheduled run (FB week 13, BB matchup 7 in progress). Nothing was changed in any league.

## Grading
- Matchup predictions graded today: 3.
  - FB-A wk 12 vs team 15: 64% (logged 11-24) -> won 132.7-92.4 (Brier 0.130). It was 88% by Sunday 11-29.
  - FB-B wk 12 vs team 4: 60% (logged 11-24) -> lost 109.7-141.0 (Brier 0.360). It was 51% by Sunday
    with Bhayshul Tuten OUT.
  - BB matchup 6 vs team 1: 34% (logged 11-23) -> lost 1-8 (Brier 0.116).
  - BB matchup 7 (logged 11-30 at 66%) is still in progress: live 7-2, model 89% today.
- Running Brier (journal, graded matchups): FB-A 0.409 (n=2), FB-B 0.245 (n=2), BB 0.386 (n=2),
  overall 0.347 (n=6). Still worse than a coin flip (0.25), but this week's three were 0.130 / 0.360 / 0.116
  (avg 0.202). Most of the damage is from the two 80%+ calls on 11-17.
  Compare track_record: FB-A 0.211 (72 matchups), FB-B 0.219 (72), BB none reported.
- Past recommendations (from 11-24):
  - FB-A trade with team 10 (Pickens+McBride for Higgins+Burden): skipped. Playoffs 34.8 -> 34.6 without it.
  - FB-A waiver Deshaun Watson for Rachaad White: **made** (bid $16, above the suggested $10-13; White
    dropped). It did not help yet: in wk 12 Cam Ward would have been the better QB (should-have-started
    list). The team still won 132.7-92.4, above its 124.2 best-by-projection lineup. Watson is now OUT and
    the most-dropped player on Sleeper (818k in 24h), so the $16 bought about one start.
  - FB-B trade with team 9 (Smith+Texans D/ST for McBride+Rice): skipped. Title 26.2 -> 15.5 without it,
    mostly from the wk 12 loss.
  - BB trade with team 6 (Randle+Ace Bailey for Bam Adebayo): skipped. Team 13 alternative (Ace Bailey+Mo
    Bamba for Cooper Flagg): skipped; Bamba has since been dropped.
- Sunday 11-29 lineup calls:
  - FB-A: keep Watson (19.0) over Cam Ward (12.0) despite rain. Wrong in hindsight: Ward is on the
    should-have-started list. The team won anyway.
  - FB-B: start Etienne for Tuten (OUT) appears to have been followed (Etienne is not on the miss list).
    Strange over Waller apparently was not: Strange is on the should-have-started list and the team scored
    109.7 vs a 116.1 best-by-projection lineup. It would not have flipped the result (lost by 31.3).
- Lessons:
  1. Repeating last week's: Tuesday football odds are stale. Both wk 12 rows moved 10+ pts by Sunday
     (64 -> 88, 60 -> 51), and the Sunday value was closer to the result both times.
  2. Weather alone (rain, wind under 15 mph) was not a good reason to doubt a QB's projection; the
     projection call held up neither way. Keep using the projection.
  3. FAAB: the Watson bid ($16) went above the suggested range for a +1.6 pts/wk gain, and the player
     lost his job within a week. For streaming-level QBs, stay at or under the 75th percentile ($10 here).

## FB-A (objective: playoff odds, under 90%)
- Standing: 6-6, seed 6. Playoffs 34.6% (stress 34.6-40.5), title 1.9% (1.9-3.1).
  Change since 11-24: playoffs -0.2 pts (34.8 -> 34.6), title +0.8 pts, after the wk 12 win.
  (ESPN's own playoff odds show 51.4%; the model is more pessimistic because both remaining games
  are against team 5.)
- This week (wk 13): vs team 5 (7-5), win 37%, projected 112.3-123.3. Wk 14 vs team 5 again: 20%, with
  George Pickens and Trey McBride both on bye. 7-7 gets in 56.6%, 6-8 4.8%, 8-6 100%.
- Track record: Brier 0.211 over 72 matchups. Favorites at 50-70% won more than expected (62% / 72%),
  so the model is a bit timid there. Lineups: avg 15.1 pts/wk on the bench, gap to the best projected
  lineup 0.0, 0 losses a projection lineup would have won.
- Flags: Deshaun Watson OUT (Cam Ward starts at QB). DK Metcalf's snap share is falling (89% -> 74%).
  Pickens (target share 24% -> 33%) and McBride (30% -> 35%) are both trending up, which raises the cost
  of trading them. Caleb Williams is QUESTIONABLE.
- Recommendations (pick one; both give up McBride):
  1. Trade with team 1: give George Pickens + Trey McBride; get Caleb Williams + Drake London |
     playoffs +2.7 .. +4.8 pts (trade_analyzer, all 5 stress tests) | medium | Wrong if Caleb Williams
     misses time (QUESTIONABLE) or if Pickens/McBride's rising target shares hold up. It fixes the wk 14
     double bye (wk 14 lineup 96.3 -> 101.0) but makes the playoff-week lineup worse (107.8 -> 104.1),
     so it trades title equity for playoff odds. Win-win for team 1 (+2.3..+3.8 title); team 1 is 7-5 and
     95% to make it, so it is not the team you are chasing. Looks fair in the app (33.7 vs 32.9 season avg).
  2. Trade with team 10: give Trey McBride + Seahawks D/ST; get Chris Olave | playoffs +2.0 .. +3.0 pts
     (all 5 stress tests) | medium | Wrong if the streamed D/ST (Buccaneers, free agent) scores well under
     Seahawks D/ST, or Hockenson's TE production drops. Playoff weeks are about flat (107.8 -> 107.9). It
     lifts team 10's title odds +4.0..+6.2, so it helps a title favorite.
  - Considered, not recommended: waiver Drew Lock (QB, SEA) for Tank Dell (+1.0 pts/wk, playoff weeks only,
    $4-10). Cheap; worth it only if no QB trade happens.
- Decisions taken: Watson waiver made (see grading).

## FB-B (objective: title odds, playoffs over 90%)
- Standing: 7-5, seed 3. Playoffs 99.9% (stress 99.7-99.9), title 15.5% (13.9-18.4). Bye odds 0.0%.
  Change since 11-24: playoffs 0.0 pts, title -10.7 pts (26.2 -> 15.5), after the wk 12 loss to team 4.
- This week (wk 13): vs team 16 (4-8), win 68%, projected 112.8-98.3; Derrick Henry on bye. Wk 14 vs team 13
  (4-8), 66%; CeeDee Lamb on bye.
- Track record: Brier 0.219 over 72. Favorites at 50-60% won only 47%, so treat those as coin flips.
  Lineups: gap to the best projected lineup 1.2/wk (up from 0.8), 1 loss a projection lineup would have won
  (wk 10). Wk 12 gap was 6.4.
- Flags: Josh Jacobs and DeVonta Smith QUESTIONABLE. Derrick Henry's carries are down (18.2 -> 14.3/game);
  38% of his points are TDs. Darren Waller is being dropped widely. Travis Etienne Jr. has volume without TDs
  (buy-low). TE is position rank 10.
- Recommendations (pick one; both give up Josh Jacobs):
  1. Trade with team 1: give Josh Jacobs + DeVonta Smith; get Christian McCaffrey | title +4.7 .. +5.6 pts
     (trade_analyzer, all 5 stress tests) | medium | Wrong if Smith's 45% target share (last 3) keeps him a
     top-10 WR, or McCaffrey gets hurt. Wk 14 lineup dips (106.2 -> 104.2, a free-agent WR fills in) but the
     playoff weeks rise (113.2 -> 118.0). Win-win (team 1 playoffs +0.8..+1.4); team 1 is 6-6 and not a
     threat to the seed. Looks generous to them in the app (29.4 vs 20.3 season avg), so it should get accepted.
  2. Trade with team 9: give Josh Jacobs; get Trey McBride + Vikings D/ST | title +3.2 .. +8.4 pts (all 5
     stress tests) | low-medium | Wrong if team 9 counters (it costs them up to -1.0 title) or McBride's
     wk 14 bye matters. Needs 2 bench drops (Bengals D/ST, and Darren Waller, who becomes the backup TE).
     Fixes the TE hole (rank 10).
- Decisions taken: unknown (Etienne for Tuten on 11-29 appears to have been made).

## BB (objective: title odds, playoffs over 90%)
- Standing: 4-2, seed 4. Playoffs 91.8% (stress 66.7-94.2), title 21.9% (5.4-21.9). Bye 49.6%.
  Change since 11-24: playoffs -0.1 pts, title -3.4 pts, after the 1-8 loss in matchup 6. The weakest stress
  test is still "last-15-day form" (playoffs 66.7%, title 5.4%). Injured: Stephen Curry, RJ Barrett.
- This week (matchup 7): vs team 8 (1-5), live 7-2, model 89% (logged 66% on 11-30). Next: team 4 (79%),
  team 6 (74%).
- Track record: 4-2 (categories 5-4, 7-2, 6-3, 5-4, 3-6, 1-8). Category ranks: PTS 3, FG% 4; weakest
  3PM 8, AST 7, FT% 7. Two straight losses.
- Recommendations (pick one; both with team 6):
  1. Trade with team 6: give Ja Morant + Brook Lopez; get Bam Adebayo | title +2.0 .. +4.6 pts
     (trade_analyzer, all 5 stress tests) | medium | Wrong if Morant (rater -1.9 over 5 games) returns to
     form, or the lost 3PM/AST (-6.1 / -6.6 pts of category win %) matters more than REB/STL/TO gains
     (+12.8 / +14.0 / +9.8). Frees a roster spot for a streamer (Grayson Allen +3.8% weekly win). It helps
     team 6 (2-3-1) +2.4..+8.9 playoffs. Looks lopsided toward you in the app (they get 2.9 rater, give 9.0),
     so expect pushback.
  2. Trade with team 6: give Zion Williamson + Julius Randle; get Anthony Davis | title +1.7 .. +5.1 pts |
     low-medium | Wrong if the PTS (-10.4) and AST (-7.6) losses outweigh TO (+16.8) and BLK/REB/FT% (+6 each);
     the best lineup by rater gets slightly worse (-1.0). Looks fair-to-generous in the app (13.5 vs 10.8).
- Decisions taken: none of the 11-24 trades.
