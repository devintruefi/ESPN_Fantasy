"""Game-level expected stats (nbaproj) on a small made-up league."""

import pytest

from espn_fantasy_hub import nbaproj as NP
from espn_fantasy_hub.sports import BASKETBALL_SPORT

STAT = BASKETBALL_SPORT.stat
IDS = {STAT(str(i)): str(i) for i in range(0, 60) if STAT(str(i))}
SEASON = 2027


def line(minutes, scale=1.0):
    """A box score proportional to minutes (per 36: 18 pts on 15 FGA, 6 reb, 5 ast...)."""
    f = minutes / 36 * scale
    fga, fgm, tpa, tpm, fta, ftm = 15 * f, 7 * f, 5 * f, 2 * f, 4 * f, 3 * f
    return {"MIN": minutes, "FGA": fga, "FGM": fgm, "3PA": tpa, "3PM": tpm, "FTA": fta, "FTM": ftm,
            "PTS": 2 * fgm + tpm + ftm, "REB": 6 * f, "OREB": 1.5 * f, "AST": 5 * f, "STL": 1.2 * f,
            "BLK": 0.6 * f, "TO": 2 * f}


def player(pid, name, pos, team, games, status="ACTIVE"):
    stats = []
    for per, gid, ln in games:
        stats.append({"statSourceId": 0, "statSplitTypeId": 5, "seasonId": SEASON, "scoringPeriodId": per,
                      "proTeamId": team, "externalId": gid,
                      "stats": {IDS[k]: v for k, v in ln.items()} if ln else {}})
    return {"player": {"id": pid, "fullName": name, "defaultPositionId": pos, "proTeamId": team,
                       "injuryStatus": status, "stats": stats}}


def league_raw(star_sits=(), wing_status="ACTIVE"):
    """Team 1 (star PG, wing SG, big C, bench SF) plays team 2 every day for 12 days. The wing sits
    on ``star_sits`` days, and the star then plays 40 minutes instead of 34."""
    days = range(1, 13)
    t1 = {1: [], 2: [], 3: [], 4: []}
    t2 = {11: [], 12: [], 13: []}
    for d in days:
        gid = f"g{d}"
        wing_out = d in star_sits
        t1[1].append((d, gid, line(40 if wing_out else 34)))
        t1[2].append((d, gid, None if wing_out else line(32)))
        t1[3].append((d, gid, line(30)))
        t1[4].append((d, gid, line(14 + (6 if wing_out else 0))))
        for pid, m in ((11, 36), (12, 34), (13, 30)):
            t2[pid].append((d, gid, line(m)))
    pos = {1: 1, 2: 2, 3: 5, 4: 3, 11: 1, 12: 3, 13: 5}
    out = [player(pid, f"P{pid}", pos[pid], 1, g, wing_status if pid == 2 else "ACTIVE") for pid, g in t1.items()]
    out += [player(pid, f"P{pid}", pos[pid], 2, g) for pid, g in t2.items()]
    return out


def test_status_chance_fades_with_time():
    assert NP.status_chance(None) == 1.0
    assert NP.status_chance("OUT", 0) == 0.0 and NP.status_chance("OUT", 1) == 0.0
    assert 0 < NP.status_chance("OUT", 3) < NP.status_chance("OUT", 6) < 1
    dtd = [NP.status_chance("DAY_TO_DAY", d) for d in range(4)]
    assert dtd[0] == pytest.approx(NP.PLAY_CHANCE["DAY_TO_DAY"])
    assert dtd == sorted(dtd) and dtd[-1] < 1
    assert NP.status_chance("INJURY_RESERVE", 10) == 0.0


def test_minutes_follow_teammates_and_rates_stay_per_minute():
    lg = NP.NbaLeague(league_raw(star_sits=(9, 10)), STAT, SEASON)
    assert set(lg.rotation(1)) == {1, 2, 3, 4}
    healthy = lg.project(1, 13, {}, opp=2, team=1)
    wing_out = lg.project(1, 13, {2: 1.0}, opp=2, team=1)
    # his 40-minute nights came with the wing out: without him he's back near 34
    assert 33 <= healthy["minutes"] <= 36
    assert wing_out["minutes"] > healthy["minutes"] + 1
    assert wing_out["notes"]["teammates_out"] == ["P2"]
    # more minutes, same per-minute production
    assert wing_out["line"]["PTS"] / wing_out["minutes"] == pytest.approx(healthy["line"]["PTS"] / healthy["minutes"])
    # the starting SG's minutes go mostly to the guard, less to the center
    big = lg.project(3, 13, {2: 1.0}, opp=2, team=1)
    assert big["minutes"] - lg.project(3, 13, {}, opp=2, team=1)["minutes"] < wing_out["minutes"] - healthy["minutes"]


def test_back_to_back_and_status_lower_the_expectation():
    lg = NP.NbaLeague(league_raw(), STAT, SEASON)
    base = lg.project(1, 13, {}, opp=2, team=1)
    b2b = lg.project(1, 13, {}, opp=2, team=1, back_to_back=True)
    assert b2b["minutes"] < base["minutes"] and b2b["notes"]["back_to_back"]
    dtd = lg.project(1, 13, {}, opp=2, team=1, status="DAY_TO_DAY")
    assert dtd["play_chance"] == pytest.approx(NP.PLAY_CHANCE["DAY_TO_DAY"])
    assert NP.line_with_chance(dtd)["PTS"] == pytest.approx(dtd["play_chance"] * dtd["line"]["PTS"])


def test_game_lines_reads_teammate_status_and_silent_absences():
    sched = lambda team, period: {"opp_id": 2 if team == 1 else 1} if 1 <= period <= 20 else None
    out_raw = league_raw(wing_status="OUT")
    gl = NP.GameLines(lambda: out_raw, STAT, SEASON, sched, today=13)
    assert gl.available
    first = gl.get(1, 13)
    assert first["notes"]["teammates_out"] == ["P2"]
    assert gl.get(1, 13) is first                       # memoized
    assert gl.get(1, 25) is None                        # no game that day
    healthy = NP.GameLines(lambda: league_raw(), STAT, SEASON, sched, today=13).get(1, 13)
    assert first["minutes"] > healthy["minutes"]
    # healthy tag but he sat the team's last three games: assume a coin flip
    silent = NP.GameLines(lambda: league_raw(star_sits=(10, 11, 12)), STAT, SEASON, sched, today=13)
    silent.league
    assert silent.sit_chance(2, 1, 0) == NP.SILENT_OUT


@pytest.mark.parametrize("loader", [lambda: None, lambda: [], lambda: (_ for _ in ()).throw(RuntimeError("down"))])
def test_game_lines_fail_soft(loader):
    gl = NP.GameLines(loader, STAT, SEASON, lambda t, p: {"opp_id": 2}, today=1)
    assert not gl.available and gl.error
    assert gl.get(1, 1) is None
