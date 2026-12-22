# ESPN Fantasy Hub — notes for Claude

MCP server for ESPN fantasy football + basketball. Python 3.10+, built on
`espn-api` (request layer + ID maps only) and the MCP Python SDK (FastMCP).

## Layout
- `src/espn_fantasy_hub/espn.py` — cached raw ESPN fetches (`LeagueClient`), error mapping.
- `views.py` — pure parsing of raw ESPN JSON into compact dicts (`LeagueView`, `ProSchedule`).
- `analysis.py` — lineup check; `strategy.py` — power rankings, categories, upgrades, projections.
- `projections.py` — public ESPN projection feed scored with league rules; `ffmodel.py` — football world,
  season sim, stress-test `SCENARIOS`; `trades.py` — football trade evaluation/search.
- `catmodel.py` — category G-scores and weekly matchup model; `catseason.py` — basketball season sim,
  stress tests, category trades.
- `intel.py` — league memory and track record; `external.py` — outside fetches (Sleeper, nflverse, id map,
  ESPN site scoreboards, Open-Meteo), cached and fail-soft; `insights.py` — pure logic on that data.
- `writes.py` — move payloads, lineup planning, POST to ESPN; `service.py` (`Hub`) — one method per tool.
- `server.py` — FastMCP tools/prompts + INSTRUCTIONS; `remote.py` — token-protected stateless HTTP (Vercel).
- `app.py` — Vercel entry (Python preset). `cli.py` — stdio server, `setup`, `doctor`.

## Rules of thumb
- Keep `views`/`analysis`/`strategy` pure (no network) so they're testable on fixtures.
- ESPN stat splits: `statSourceId` 0 actual / 1 projected; `statSplitTypeId` football 0 season, 1 week;
  basketball 0 season, 1/2/3 last 7/15/30, 5 single game. Box-score matchup totals have ids ending in `null`.
- ESPN sometimes sends stats as text: use `views.num()` before arithmetic.
- espn-api's football stat map has duplicate names (61 is receiving yards *per game*); see `FOOTBALL_STAT_FIXES`.
- Basketball day math uses US Eastern (`ESPN_TZ`); display uses the configured time zone.
- Basketball is valued one GAME at a time (`nbaproj.py`, user's standing rule). Each game's expected line =
  chance he plays x expected minutes x per-minute rates x environment:
  - minutes: recent (recency-weighted), plus minutes freed by rotation teammates who are out (injury tag in
    ESPN's feed, faded for later days; a healthy-tagged player who sat 3 straight counts 50% out), minus
    back-to-back and blowout risk;
  - rates: recent per-minute volume shrunk toward his season; shooting % shrunk toward season then league;
  - environment: opponent pace and per-category defense;
  - chance: injury status (`status_chance`, fades with days ahead) and his own rest rate on back-to-backs.
  `view.game_lines` (`GameLines`, lazy, 30-min cached feed) feeds `catseason.game_values` (daily lineups:
  line weighted by how much each category can still swing this matchup, in win-% points),
  `strategy._remaining_production` (matchup odds, `streaming_options`, `matchup_projection`) and the
  `expected_stats` tool. If the feed fails, everything falls back to season/last-15 averages and says so.
  Retune with `tests/tools/backtest_nbaproj.py` (backtest before changing any tunable; keep what wins).
- Before any basketball lineup, pickup or weekly plan, check: the pickup cap for this matchup, both teams'
  injury tags AND their NBA teammates' (who's out changes minutes), back-to-backs, game times vs the
  first tip (late moves count tomorrow), and `expected_stats` for the close calls. Say what was missing.
- `lineupLocked` describes the current scoring period only; future days use game start times.
- Moves are always preview-first (`confirm=false`) and gated by `ESPN_ALLOW_WRITES`.
- GM rules: objective = playoff odds under 90%, else title; starters only; a "clear win" helps in every
  stress test; trade lineup math gives every team the best free agent per position (holes vs waivers).
- Empty slots get filled (user's standing rule): any team with no eligible starter for a slot (no D/ST,
  bye, injury) is assumed to pick up the best free agent for it before the week starts, and every team
  starts its best healthy lineup. `FootballWorld.lineup_total` does this by default; pass `fill=False`
  only when pricing the user's own pickup against the real hole (waiver advice, best adds).
- Basketball pickups (user's standing rule): a move made after that day's first game has started takes
  effect the next day for both sides: the player added can't play until tomorrow, and the player dropped
  still plays today. So make tomorrow's add any time today. `streaming_options` models this.
- Read the raw settings (`league_settings raw=true`) before planning moves. Roster `positionLimits` are
  enforced by ESPN (the basketball league allows at most 4 centers; `add_player`/`streaming_options` check it).
  `matchupAcquisitionLimit` 1 + `matchupLimitPerScoringPeriod` true is NOT "1 add per day": it is a per-matchup
  cap of 1 per day in the matchup that has NBA games, usable any day (several a day is fine). No-game days
  (Thanksgiving, Christmas Eve, NBA Cup final, All-Star break) lower it: 7 in a full week, 5 or 6 in some.
  Check the cap every week before planning pickups (confirmed by the user and the league's history). `rosterLocktimeType`
  FIRSTGAME_SCORINGPERIOD is why late moves take effect the next day.
- Waiver claims: `pending_claims` lists the queue with ids; `cancel_claim` withdraws one (WAIVER +
  executionType CANCEL + relatedTransactionId). Several claims sharing one drop = only one can win.
- Speed matters on Vercel (120 s limit, clients may time out sooner): avoid `statistics.mean` in hot loops;
  `find_trades` has a time budget and reports coverage.
- Outside data must never break a tool: fetchers return None on failure and tools say what was missing.
- Scheduled briefings and the decision journal live on the `gm-journal` branch (no deploys from it).
- Never commit secrets (`.env*`, `.vercel/`, config.toml are gitignored). `/health` shows yes/no only.

## Working on the code
- Change only what the task needs, with the least code that does it.
- Work on a branch and open a pull request, because `main` is live. Merge when the checks pass and the user says
  go. Scheduled briefings are the exception: they commit straight to `gm-journal`, never to `main`.
- This repo is public. No league, team or manager names, no account ids, no keys, in any file or commit.
- Ask the user first: anything that changes how moves are sent to ESPN or who can reach the server.
- When to use each skill: @.claude/superpowers.md
- This file loads in every session. Keep it under 200 lines and put long explanations in `docs/`.
  `scripts/check_claude_setup.py` fails when it gets too big.

## Test / deploy
- Set up once: `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`. CI runs the same tests on every pull request.
- `.venv/bin/pytest` (all offline). Fixtures: `tests/fixtures/*.json.gz`, refreshed with `tests/tools/capture_fixtures.py`.
- Pushing to `main` auto-deploys via the linked Vercel project (Python preset, entry `app.py`).
- Live check: `GET /health`, then MCP at `/mcp/<MCP_ACCESS_TOKEN>` (Streamable HTTP, JSON responses, POST only).
