# 2026-12-22 weekly review

Read-only scheduled run (FB week 16; BB matchup 10 in progress). Nothing was changed in any league. Both football
teams lost in playoff round 1 and are out of the title race. FB trade deadlines have passed; BB's is Fri 3-5.

## Grading
- Matchup predictions graded today: 3 (1 win, 2 losses).
  - FB-A wk 15 vs team 7: 25% (logged 12-15) -> lost 94.4-151.2 (Brier 0.063). Also 25% on Sunday 12-20.
  - FB-B wk 15 vs team 9: 74% (logged 12-15) -> lost 95.2-110.4 (Brier 0.548). It was 72% on Sunday.
  - BB matchup 9 vs team 6: 64% (logged 12-14) -> won 7-2 (Brier 0.130). It was 80% at a live 4-5 on 12-15.
- Running Brier (journal, graded matchups): FB-A 0.208 (n=5), FB-B 0.323 (n=5), BB 0.260 (n=5), overall 0.264
  (n=15). Was 0.268 last week; this week's three averaged 0.247. Still slightly worse than a coin flip (0.25), on a
  small sample. Compare track_record: FB-A 0.212 (89 matchups), FB-B 0.224 (89), BB none reported.
- Season-odds rows: FB title rows stay ungraded until the playoffs end (README rule), but all will grade 0.
- Past recommendations (from 12-15): none made.
  - FB-B, Golden + DeVonta Smith for Bowers + DJ Moore (team 8): skipped, and it would have flipped the game. Moore
    26.3 for Golden 6.4 and Bowers 15.5 for Tremble 14.0 makes 116.6 against 110.4. One result, not proof of the
    model: it had projected the wk 15 lineup 0.9 worse with the trade.
  - FB-B, Tuten for McBride (team 9): skipped; no help in wk 15 (McBride 10.1, Tremble 14.0).
  - FB-A trades (teams 10 and 15): skipped; neither covers a 56.8-point loss.
  - BB trades (Barnes from team 4; VanVleet + Gillespie from team 2): skipped. Team 2 dropped Gillespie on 12-21.
- Sunday calls (12-20):
  - FB-A, Metcalf over Hockenson at FLEX: not followed, and that was right (15.2 vs 12.7).
  - FB-B, keep Burrow over Love: followed, and it cost 10.8 (15.9 vs 26.7); not enough alone to win (lost by 15.2).
  - FB-B, Drew Stevens over Tucker at K: not followed (Tucker 8.5; Stevens' score not checked).
- Lessons:
  1. FB-B was favored in all 5 graded picks and lost 3 (the 60%, 69% and 74% ones). Its 70-80% favorites have won
     64% in track_record (n=11). Shade FB-B favorites toward 50%.
  2. Tremble (added 12-17 after the TE warnings) scored 14.0, so filling the hole worked. The loss came from Lamb
     (3.1) and Golden (6.4).
  3. BB title odds can halve in a week the team wins. Read them with the range, not as one number.

## FB-A (season objective over: eliminated)
- Standing: 6-8, seed 6, lost in round 1. Playoffs 100% (made it; no stress range). Title 0%. Change since 12-15:
  title -4.4 pts.
- This week (consolation): at team 1, projected 109.6-108.2, win 51%.
- Track record: Brier 0.212 over 89 matchups. Favorites at 50-60% won 66% (timid); 70-80% won 67%; 80%+ won 10/10.
  Lineups: 14.3 pts/wk left on the bench, gap to the best projected lineup 0.0, 0 losses a projection lineup would
  have won.
- Flags: Bijan Robinson QUESTIONABLE (Sun 1:00 PM ET); Skattebo is the listed backup but plays Monday.
- Recommendations: hold. The best waiver add is worth +0.8 pts/wk and there is no title left to win.
- Decisions taken: no roster moves since 12-15.

## FB-B (season objective over: eliminated)
- Standing: 8-6, seed 4, lost in round 1. Playoffs 100% (made it; no stress range). Title 0%. Change since 12-15:
  title -18.4 pts.
- This week (consolation): vs team 3, projected 116.1-111.1, win 53%.
- Track record: Brier 0.224 over 89. Favorites at 50-60% won 49% (coin flips); 60-70% won 69%; 70-80% won 64%.
  Lineups: 14.1 pts/wk left on the bench, gap to the best projected lineup 1.0, 1 loss a projection lineup would
  have won.
- Flags: Burrow, Jacobs and Waller QUESTIONABLE. Love and Jacobs play Fri 1:00 PM ET, before Burrow (Sat 4:30 PM
  ET), so the QB choice has to be made by Friday.
- Recommendations: hold. The best add (TE Juwan Johnson for DeVonta Smith) is +1.6 pts/wk by projections and -1.0 by
  season averages.
- Decisions taken: +Tommy Tremble / -Tank Dell (12-17); 12-15 trades not made.

## BB (objective: title odds; playoffs are right at the 90% line)
- Standing: 6-3, seed 3. Playoffs 89.5% (stress 83.3-99.8), title 11.6% (10.6-36.9). Bye 29.7%.
  Change since 12-15: playoffs -3.3 pts (92.8 -> 89.5), title -11.6 pts (23.2 -> 11.6), despite the 7-2 win.
  The 36.9% is the "injured players don't return" test. None of this team's players are modeled as injured, so that
  gap is rivals getting players back. The cause of the week's drop itself was not isolated.
- This week (matchup 10): vs team 7 (4-4-1), live 6-3, 85%. Projected 6-3: leading REB, PTS, BLK, 3PM, FG%, AST
  (toss-up); trailing FT%, STL, TO. Next: team 5 (69%), team 2 (38%), team 10 (60%).
- Track record: 6-3. Category win rate: PTS 78%, STL 67%, TO 33%, FT% 44%. Rank: STL 2, PTS 3; weakest TO 10, FT% 7.
- Recommendations (pick one; both are with team 6). The 90% rule is a borderline call: season_outlook says 89.5%, but
  trade_analyzer measured title odds, so the playoff-odds change is not reported.
  1. Trade with team 6: give Zion Williamson + Julius Randle; get Anthony Davis | title +2.4 .. +5.0 pts
     (trade_analyzer, all 5 stress tests) | medium | Wrong if Davis misses time (he sat out 12-18, played 35 minutes
     12-20) or if AST -12.2, PTS -11.2 and 3PM -8.8 pts of category win % outweigh TO +18.6, BLK +15.4 and REB +12.0.
     Frees a roster spot (best lineup by rater -0.9 before refilling it). Looks good to them in the app (they get
     15.0 rater, give 12.0). Repeat of 12-01, now with a better worst case (was +1.7). It would put the team at the
     4-center limit.
  2. Trade with team 6: give Ace Bailey + Ja Morant; get Bam Adebayo | title +1.3 .. +2.7 pts (all 5 stress tests) |
     low | Wrong if 3PM -13.5, AST -10.4 and FT% -7.3 cost more than REB +15.5, TO +13.2 and BLK +7.7. Expect a no:
     they give 9.9 rater and get 7.0. Also reaches the 4-center limit.
  - Checked and passed over: Zion + Bailey for Edgecombe + Derrick White (team 2), +1.1 .. +3.7, because it helps a
    title rival and cuts the best lineup by 9.3 rater. Bailey + Randle for Adebayo fails 1 of 5 stress tests.
  - Stream, not a recommendation: only Curry, Barrett and Bassey play tonight, so most lineup slots are idle. Caleb
    Martin or Jamal Shead for Aaron Nesmith is about +3.0% to win this matchup (AST, STL), if added before 7:00 PM ET
    today. 5 pickups left. The season cost of losing Nesmith (strong last 15 days) was not tested.
- Decisions taken: +Nesmith / -Tristan da Silva (12-17), +Burries / -Oubre (12-18), +Bassey / -Cissoko (12-21);
  12-15 trades not made.
