import datetime as dt
import json
import pytest

from espn_fantasy_hub.config import LeagueConfig
from espn_fantasy_hub.views import ProSchedule, find_split, player_of
from espn_fantasy_hub.sports import BASKETBALL_SPORT

from conftest import BASKETBALL_NOW, make_hub


def small(out, limit=30000):
    assert len(json.dumps(out, separators=(",", ":"))) < limit
    return out


def test_settings_categories(basketball_hub):
    s = basketball_hub.league_settings()
    assert s["format"] == "Head-to-head each category"
    assert len(s["categories"]) == 8
    assert "FG%" in s["categories"]
    assert s["roster"]["starters"] == 10


def test_standings_category_totals(basketball_hub):
    rows = basketball_hub.standings()["standings"]
    assert len(rows) == 10
    assert all("points_for" not in r for r in rows)
    assert set(rows[0]["season_category_totals"]) <= {"FT%", "REB", "PTS", "BLK", "3PM", "STL", "AST", "FG%"}


def test_roster_rater_and_averages(basketball_hub):
    out = small(basketball_hub.roster(detail=True), 40000)
    p = out["players"][0]
    assert "rater" in p and "season" in p["rater"]
    assert "fpts" not in p  # category league
    assert set(p["season_avg"]) >= {"PTS", "REB", "AST", "FG%"}
    assert p["season_avg"]["FG%"] < 1
    assert "l15_avg" in p
    for row in out["players"]:
        assert all(e in ("PG", "SG", "SF", "PF", "C", "G", "F", "UT") for e in row.get("eligible", []))


def test_scoreboard_categories(basketball_hub):
    out = basketball_hub.scoreboard(period=10)
    assert len(out["matchups"]) == 5
    m = out["matchups"][0]
    assert len(m["categories"]) == 8
    assert m["home"]["cats"].count("-") == 2


def test_matchup_without_lineups(basketball_hub):
    out = basketball_hub.matchup(period=10)
    assert out["status"] == "final"
    assert "note" in out["you"]  # ESPN keeps no box scores for old seasons
    assert {c["leader"] for c in out["categories"]} <= {"you", "opp", "tied"}


def test_player_card_game_log(basketball_hub):
    out = basketball_hub.player(name="James Harden")
    assert out["name"] == "James Harden"
    assert 1 <= len(out["last_10_games"]) <= 10
    assert all(g["line"] == "DNP" or "PTS" in g["line"] for g in out["last_10_games"])


def test_free_agents_sorted_by_rater(basketball_hub):
    rows = basketball_hub.free_agents(limit=10)["players"]
    vals = [r.get("rater", {}).get("l15") for r in rows if r.get("rater", {}).get("l15") is not None]
    assert vals == sorted(vals, reverse=True)


def _in_season_hub(data, day: dt.date):
    pro = ProSchedule(data["pro_schedule"], BASKETBALL_SPORT, dt.timezone.utc)
    period = next(p for p, d in pro.period_date.items() if d == day)
    data["core"]["scoringPeriodId"] = period
    for t in data["core"]["teams"]:
        for e in t["roster"]["entries"]:
            e["playerPoolEntry"]["lineupLocked"] = False
    for w in data["pool"]["players"]:  # fixture is from the season's last day: all locked
        w["lineupLocked"] = False
    now = dt.datetime.combine(day, dt.time(17, 0), tzinfo=dt.timezone.utc)  # noon US Eastern
    cfg = LeagueConfig(sport="basketball", league_id=1631984064, season=2023, team_id=1)
    return make_hub([(cfg, data)], now), period


def test_daily_lineup_check_flags_idle_starters(basketball_data):
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.lineup_check()
    view = hub.view(hub.handles()[0])
    starters = out["starters"]
    no_game = [s for s in starters if s["game"] == "no game"]
    for s in no_game:
        assert any(s["name"] in i["problem"] for i in out["issues"]), s
    # every suggested starter actually plays that day
    bench_games = {b["name"]: b["game"] for b in out["bench"]}
    for move in out["suggested_moves"]:
        assert bench_games[move["start"]] != "no game"
    # games-left counts are computed from the real NBA schedule
    roster = hub.roster()
    assert any(p["games"]["left_this_week"] > 0 for p in roster["players"])
    assert all(p["games"]["left_this_week"] <= p["games"]["next_7_days"] for p in roster["players"])


def test_points_league_variant(basketball_data):
    core = basketball_data["core"]
    core["settings"]["scoringSettings"]["scoringType"] = "H2H_POINTS"
    for t in core["teams"]:
        for e in t["roster"]["entries"]:
            for s in player_of(e).get("stats") or []:
                if s["statSourceId"] == 0 and s["statSplitTypeId"] in (0, 2):
                    s["appliedAverage"] = 30.0 if s["statSplitTypeId"] == 2 else 25.0
                    s["appliedTotal"] = 25.0 * 60
    cfg = LeagueConfig(sport="basketball", league_id=1631984064, season=2023, team_id=1)
    hub = make_hub([(cfg, basketball_data)], BASKETBALL_NOW)
    p = hub.roster()["players"][0]
    assert p["fpts"]["season_avg"] == 25 and p["fpts"]["l15_avg"] == 30
    assert "categories" not in hub.league_settings()
    out = hub.lineup_check()
    if not out.get("note"):   # a game's expected fpts: half season (25), half last 15 days (30)
        assert out["value_metric"] == "expected fpts this game"
        healthy = [s for s in out["starters"] + out["bench"] if not s.get("injury")]
        assert healthy and all(s["value"] == 27.5 for s in healthy)


def test_matchup_total_split_prefers_null_tagged():
    from espn_fantasy_hub.views import matchup_total_split
    player = {"stats": [
        {"id": "012023", "statSourceId": 0, "statSplitTypeId": 1, "scoringPeriodId": 0, "stats": {"0": 99}},
        {"id": "05null", "statSourceId": 0, "statSplitTypeId": 5, "scoringPeriodId": 0, "stats": {"0": 42}},
    ]}
    assert matchup_total_split(player)["stats"]["0"] == 42
    assert matchup_total_split({"stats": [{"id": "01null", "statSourceId": 0, "statSplitTypeId": 1, "scoringPeriodId": 0}]})


def test_tomorrow_wording_and_limits(basketball_data):
    import copy
    two_week = copy.deepcopy(basketball_data)
    hub, period = _in_season_hub(two_week, dt.date(2023, 1, 10))
    # a matchup spanning two weeks: unsure how ESPN counts, so just echo the setting
    assert hub.lineup_check()["pickups"]["limit"] == "1 per day"
    sched = basketball_data["core"]["settings"]["scheduleSettings"]
    sched["matchupPeriods"] = {k: [int(k)] for k in sched["matchupPeriods"]}
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.lineup_check(days_ahead=1)
    assert all("today" not in i["problem"] for i in out["issues"])
    assert any("tomorrow" in i["problem"] for i in out["issues"] if "no game" in i["problem"]) or not any(
        "no game" in i["problem"] for i in out["issues"])
    s = hub.league_settings()
    assert s["waivers_and_free_agents"]["add_limit"].startswith("ESPN setting says 1 per day")
    # ESPN's "1 per scoring period" is a per-matchup total: 1 x the week's days with NBA games
    assert out["pickups"]["limit"].startswith("7 this matchup (1 per game day")
    assert out["pickups"]["pickups_left_this_matchup"] == 7 - out["pickups"]["pickups_this_matchup"]


def test_daily_pickup_options_play_that_day(basketball_data):
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.lineup_check()
    with_options = 0
    for issue in out["issues"]:
        assert "_needs_pickup_slot" not in issue
        for o in issue.get("free_agent_options", []):
            assert o["game"] != "no game"
        with_options += bool(issue.get("free_agent_options"))
    assert with_options >= 1


def test_matchup_projection_categories(basketball_data):
    core = basketball_data["core"]
    core["status"]["currentMatchupPeriod"] = 10
    for m in core["schedule"]:
        if m["matchupPeriodId"] >= 10:
            m["winner"] = "UNDECIDED"
    for m in basketball_data["scoreboard_10"]["schedule"]:
        m["winner"] = "UNDECIDED"
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.matchup_projection()
    assert out["remaining_games_counted"]["you"] > 0
    cats = out["categories"]
    assert len(cats) == 8
    for c in cats:
        assert c["projected_leader"] in ("you", "opp", "tied")
        if c["cat"] not in ("FG%", "FT%"):
            assert c["you_projected"] >= c["you_now"]  # counting stats only go up
        else:
            assert 0 <= c["you_projected"] <= 1
    w, l, t = map(int, out["projected_score"].split("-"))
    assert w + l + t == 8
    assert "assumptions" in out


def test_matchup_projection_points_variant(basketball_data):
    core = basketball_data["core"]
    core["settings"]["scoringSettings"]["scoringType"] = "H2H_POINTS"
    core["status"]["currentMatchupPeriod"] = 10
    for m in core["schedule"]:
        if m["matchupPeriodId"] >= 10:
            m["winner"] = "UNDECIDED"
    for t in core["teams"]:
        for e in t["roster"]["entries"]:
            for s in player_of(e).get("stats") or []:
                if s["statSourceId"] == 0 and s["statSplitTypeId"] == 0:
                    s["appliedAverage"] = 30.0
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.matchup_projection()
    pts = out["points"]
    assert pts["you_projected"] >= pts["you_now"]
    assert out["projected_result"]


def test_streaming_options_rank_pickups_for_this_matchup(basketball_data):
    core = basketball_data["core"]
    core["status"]["currentMatchupPeriod"] = 10
    for m in core["schedule"]:
        if m["matchupPeriodId"] >= 10:
            m["winner"] = "UNDECIDED"
    for m in basketball_data["scoreboard_10"]["schedule"]:
        m["winner"] = "UNDECIDED"
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.streaming_options(day=0)
    assert 0 <= out["win_pct_now"] <= 100
    assert out["drop"]
    rows = out["best_pickups"]
    assert rows, out
    assert rows == sorted(rows, key=lambda r: -r["win_pct"])
    for r in rows:
        assert r["games_this_matchup"] >= 1 and 0 <= r["win_pct"] <= 100
    # a pickup can only add games, so the best one never does worse than just dropping
    assert rows[0]["win_pct"] >= out["win_pct_after_drop_only"] - 1e-6
    # tomorrow's pickup counts fewer (or equal) games than today's
    tom = hub.streaming_options(day=1, drop=out["drop"])
    top_today = {r["add"]: r["games_this_matchup"] for r in rows}
    for r in tom["best_pickups"]:
        if r["add"] in top_today:
            assert r["games_this_matchup"] <= top_today[r["add"]]


def test_streaming_pickup_after_first_tip_plays_tomorrow(basketball_data):
    core = basketball_data["core"]
    core["status"]["currentMatchupPeriod"] = 10
    for m in core["schedule"]:
        if m["matchupPeriodId"] >= 10:
            m["winner"] = "UNDECIDED"
    for m in basketball_data["scoreboard_10"]["schedule"]:
        m["winner"] = "UNDECIDED"
    day = dt.date(2023, 1, 10)
    hub, period = _in_season_hub(basketball_data, day)
    early = hub.streaming_options(day=0)
    assert early["pickup_plays_from"] == str(day)          # noon ET: before the first tip
    pro = ProSchedule(basketball_data["pro_schedule"], BASKETBALL_SPORT, dt.timezone.utc)
    late_now = pro.first_start(period) + dt.timedelta(minutes=30)
    cfg = LeagueConfig(sport="basketball", league_id=1631984064, season=2023, team_id=1)
    late_hub = make_hub([(cfg, basketball_data)], late_now)
    late = late_hub.streaming_options(day=0)
    assert late["pickup_plays_from"] == str(day + dt.timedelta(days=1))   # games started: next day


def test_streaming_options_recent_form(basketball_data):
    core = basketball_data["core"]
    core["status"]["currentMatchupPeriod"] = 10
    for m in core["schedule"]:
        if m["matchupPeriodId"] >= 10:
            m["winner"] = "UNDECIDED"
    for m in basketball_data["scoreboard_10"]["schedule"]:
        m["winner"] = "UNDECIDED"
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.streaming_options(day=0, recent=True)
    assert out["best_pickups"] and "last-15-day" in " ".join(out["notes"])


def test_auto_lineup_starts_everyone_who_plays(basketball_data, monkeypatch):
    from espn_fantasy_hub import writes
    day = dt.date(2023, 1, 10)
    hub, period = _in_season_hub(basketball_data, day)
    view = hub.view(hub.handles()[0])
    entries = view.roster_entries(view.my_team_id)
    plan, steps, warnings = writes.auto_lineup(view, entries, period, lambda w: 1.0)
    new_slot = {player_of(e)["id"]: e["lineupSlotId"] for e in entries}
    for pid, frm, to in plan:
        new_slot[pid] = to
    sport = view.sport
    starters = [e for e in entries if sport.is_starting_slot(new_slot[player_of(e)["id"]])]
    plays = lambda e: bool(view.pro.game(player_of(e).get("proTeamId"), period))
    # every starter is in a slot he's eligible for, and slot counts hold
    for e in starters:
        assert new_slot[player_of(e)["id"]] in player_of(e)["eligibleSlots"]
    for sid, cap in view.slot_counts.items():
        if sport.is_starting_slot(sid):
            assert sum(1 for v in new_slot.values() if v == sid) <= cap
    # nobody healthy with a game sits while a starter without a game holds a slot he could take
    for e in entries:
        pid = player_of(e)["id"]
        if sport.is_starting_slot(new_slot[pid]) or e["lineupSlotId"] == sport.ir_slot or not plays(e):
            continue
        if view._injury(e, player_of(e)) in ("OUT", "INJURY_RESERVE", "SUSPENSION"):
            continue
        for s in starters:
            if not plays(s):
                assert new_slot[player_of(s)["id"]] not in player_of(e)["eligibleSlots"], (player_of(e)["fullName"], player_of(s)["fullName"])


def test_future_lineup_uses_future_roster_type():
    from espn_fantasy_hub import writes
    assert writes.lineup_payload(1, "{S}", 40, [(1, 12, 0)], future=True)["type"] == "FUTURE_ROSTER"
    assert writes.lineup_payload(1, "{S}", 40, [(1, 12, 0)])["type"] == "ROSTER"


def test_auto_lineup_crowded_day_keeps_the_best(basketball_data):
    from espn_fantasy_hub import writes
    day = dt.date(2023, 1, 10)
    hub, period = _in_season_hub(basketball_data, day)
    view = hub.view(hub.handles()[0])
    entries = view.roster_entries(view.my_team_id)
    # pretend everyone has a game today: more players than slots
    for e in entries:
        tid = player_of(e).get("proTeamId")
        if not view.pro.game(tid, period):
            view.pro.by_team.setdefault(tid, {})[period] = [{"date": None, "homeProTeamId": tid, "awayProTeamId": 0}]
    vals = {player_of(e)["id"]: i for i, e in enumerate(entries)}
    try:
        plan, _, warnings = writes.auto_lineup(view, entries, period, lambda w: vals[player_of(w)["id"]])
    except writes.MoveError:
        plan, warnings = [], []
    slot = {player_of(e)["id"]: e["lineupSlotId"] for e in entries}
    for pid, frm, to in plan:
        slot[pid] = to
    sport = view.sport
    healthy = [e for e in entries if e["lineupSlotId"] != sport.ir_slot
               and view._injury(e, player_of(e)) not in ("OUT", "INJURY_RESERVE", "SUSPENSION")]
    started = {pid for pid, s in slot.items() if sport.is_starting_slot(s)}
    sitting = [e for e in healthy if player_of(e)["id"] not in started]
    for e in sitting:   # nobody sitting could replace a lower-value starter in a slot he's eligible for
        for s in healthy:
            sp = player_of(s)["id"]
            if sp in started and vals[sp] < vals[player_of(e)["id"]]:
                assert slot[sp] not in player_of(e)["eligibleSlots"], (player_of(e)["fullName"], player_of(s)["fullName"])


def test_position_limit_blocks_extra_center(basketball_hub):
    view = basketball_hub.view(basketball_hub.handles()[0])
    view.settings.setdefault("rosterSettings", {})["positionLimits"] = {"5": 2, "1": -1, "0": 0}
    assert view.position_limits() == {5: 2}
    two_c = [{"defaultPositionId": 5}, {"defaultPositionId": 5}, {"defaultPositionId": 1}]
    assert view.over_position_limit(two_c) is None
    assert "at most 2" in view.over_position_limit(two_c + [{"defaultPositionId": 5}])


def test_transactions_team_filter_and_long_window(basketball_hub):
    out = basketball_hub.transactions(periods_back=40, team="1")
    assert out["covering"] == "last 41 days"
    assert all(r.get("team") == out["team"] or out["team"] in (r.get("gets") or {}) for r in out["transactions"])


def test_lineup_history(basketball_hub):
    out = small(basketball_hub.lineup_history(team="1", days_back=3))
    assert out["starting_spots_per_day"] == 10
    assert len(out["days"]) == 3
    t = out["totals"]
    assert t["games_started"] + t["unused_starting_spots"] == 10 * len(out["days"])


def _live_matchup(data):
    core = data["core"]
    core["status"]["currentMatchupPeriod"] = 10
    for m in core["schedule"]:
        if m["matchupPeriodId"] >= 10:
            m["winner"] = "UNDECIDED"
    for m in data["scoreboard_10"]["schedule"]:
        m["winner"] = "UNDECIDED"


def test_game_values_weigh_categories_that_can_still_swing(basketball_data):
    import copy
    from espn_fantasy_hub import catseason
    _live_matchup(basketball_data)
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    h = hub.handles()[0]
    view = hub.view(h)
    me = view.my_team_id
    m = hub.category_season(h, view).m
    raw = h.client.scoreboard(view.current_matchup_period, period)
    lev = catseason.category_leverage(view, m, raw, me)
    # more of a category never hurts, except turnovers; a category already decided barely counts
    for c, w in lev["weights"].items():
        assert (w <= 0) if c in m.low else (w >= 0), c
        if lev["cats"][c] < 0.005 or lev["cats"][c] > 0.995:
            assert abs(w) * m.sd[c] * 100 < 0.05, c
    entries = view.roster_entries(me)
    vals, basis = catseason.game_values(view, m, raw, me, period, entries)
    assert basis["value"] == catseason.VALUE_WIN and len(basis["categories_that_matter_most"]) == 3
    # a day-to-day tag counts the same player at his chance of playing
    w = copy.deepcopy(next(e for e in entries if not view._injury(e, player_of(e))))
    pid = player_of(w)["id"]
    healthy = catseason.game_values(view, m, raw, me, period, [w])[0][pid]
    w["playerPoolEntry"]["player"]["injuryStatus"] = "DAY_TO_DAY"
    assert catseason.game_values(view, m, raw, me, period, [w])[0][pid] == pytest.approx(0.75 * healthy)
    # a hot last 15 days raises the value of his next game in a category that still matters
    best = max((c for c in m.cats if c not in m.low and c not in catseason.RATIO_PARTS), key=lambda c: lev["weights"][c])
    w = copy.deepcopy(next(e for e in entries if not view._injury(e, player_of(e))))
    before = catseason.game_values(view, m, raw, me, period, [w])[0][pid := player_of(w)["id"]]
    stat_id = next(k for k in (find_split(player_of(w), 0, 2, view.season) or {}).get("averageStats", {})
                   if view.sport.stat(k) == best)
    find_split(player_of(w), 0, 2, view.season)["averageStats"][stat_id] += 10
    assert catseason.game_values(view, m, raw, me, period, [w])[0][pid] > before
    # a day after this matchup: no live categories, so the per-game G-score of the expected line
    later = max(view.pro.period_date) - 1
    assert catseason.game_values(view, m, raw, me, later, entries)[1]["value"] == catseason.VALUE_G


class _StubLines:
    """Stands in for nbaproj.GameLines: a fixed expected line per player id."""
    error = None

    def __init__(self, lines, chance=1.0):
        self.lines, self.chance, self.asked = lines, chance, []

    def get(self, pid, period, team=None, status=None):
        self.asked.append((pid, period))
        ln = self.lines.get(pid)
        return {"line": ln, "play_chance": self.chance, "notes": {}} if ln else None


def test_game_lines_drive_lineup_values_and_matchup_odds(basketball_data):
    from espn_fantasy_hub import catseason
    from espn_fantasy_hub.strategy import _season_avgs
    _live_matchup(basketball_data)
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    h = hub.handles()[0]
    view = hub.view(h)
    assert view.game_lines is not None            # attached for category leagues...
    me = view.my_team_id
    m = hub.category_season(h, view).m
    raw = h.client.scoreboard(view.current_matchup_period, period)
    entries = view.roster_entries(me)
    vals, basis = catseason.game_values(view, m, raw, me, period, entries)
    assert "game model unavailable" in basis["how"]   # ...and falls back when the feed is missing
    before = catseason.matchup_odds(view, m, raw, me)["win"]
    # every one of my players expected to double his usual line: values and odds rise
    doubled = {player_of(e)["id"]: {k: 2 * v for k, v in _season_avgs(view, e).items()} for e in entries}
    view.game_lines = _StubLines(doubled)
    vals2, basis2 = catseason.game_values(view, m, raw, me, period, entries)
    assert basis2["how"].startswith(catseason.GAME_MODEL_NOTE)
    assert catseason.matchup_odds(view, m, raw, me)["win"] > before
    # a player the model expects to sit counts for nothing
    pid = player_of(entries[0])["id"]
    view.game_lines = _StubLines({pid: doubled[pid]}, chance=0.0)
    assert catseason.game_values(view, m, raw, me, period, entries[:1])[0][pid] == 0.0


def test_expected_stats_says_when_the_model_is_unavailable(basketball_data):
    _live_matchup(basketball_data)
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    out = hub.expected_stats()
    assert "unavailable" in out["note"]


def test_auto_lineup_preview_shows_game_values(basketball_data, monkeypatch):
    _live_matchup(basketball_data)
    hub, period = _in_season_hub(basketball_data, dt.date(2023, 1, 10))
    hub.settings.allow_writes = True
    hub.settings.swid = "{SWID}"
    hub.settings.espn_s2 = "x"
    try:
        out = hub.set_lineup(auto=True)
    except Exception as e:   # the fixture lineup may already be the best one
        assert "Nothing to change" in str(e)
        return
    assert out["status"].startswith("PREVIEW")
    assert out["value_basis"]["value"].startswith("win-%")
    vals = list(out["game_values"].values())
    assert vals == sorted(vals, reverse=True)
