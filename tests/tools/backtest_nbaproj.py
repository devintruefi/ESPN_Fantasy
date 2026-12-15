"""Backtest the basketball game model (nbaproj) against season and last-15 averages.

    python -I tests/tools/backtest_nbaproj.py LOGS.json FIRST_DAY LAST_DAY [ODDS.json]

LOGS.json: ESPN's public player feed with per-game splits for every team (what
``LeagueClient.game_logs`` fetches, saved as one JSON list). ODDS.json (optional):
{game id: {"spread": home line, "total": ..., "teams": {"home": {"id": ...}}}}.
For each day, the model sees only earlier games plus which teammates actually sat
(known before tip in practice), and predicts every player with 5+ games who played.
Prints error per category (FGI/FTI = makes above league-average percentage),
normalized 9-category error (lower is better) and minutes error.
"""
import json
import sys

from espn_fantasy_hub import nbaproj as NP
from espn_fantasy_hub.sports import BASKETBALL_SPORT

CATS = ["PTS", "REB", "AST", "STL", "BLK", "3PM", "TO", "FGI", "FTI"]


def impact(line, lgfg=0.47, lgft=0.78):
    out = {k: line.get(k, 0.0) for k in ["PTS", "REB", "AST", "STL", "BLK", "3PM", "TO", "MIN"]}
    out["FGI"] = line.get("FGM", 0.0) - lgfg * line.get("FGA", 0.0)
    out["FTI"] = line.get("FTM", 0.0) - lgft * line.get("FTA", 0.0)
    return out


def avg(games):
    return {k: sum(g[k] for g in games) / len(games) for k in NP.NEEDED} if games else None


def run(raw, days, odds=None, season=None):
    season = season or max(s.get("seasonId", 0) for r in raw[:50] for s in r.get("player", r).get("stats") or [])
    full = NP.NbaLeague(raw, BASKETBALL_SPORT.stat, season)
    rows = []
    for day in days:
        lg = NP.NbaLeague(raw, BASKETBALL_SPORT.stat, season, before=day)
        for pid, p in full.players.items():
            g = p["games"].get(day)
            if not g or not g[2]:
                continue
            team, gid, actual = g
            hist = {per: x[2] for per, x in lg.players.get(pid, {}).get("games", {}).items() if x[2]}
            if len(hist) < 5:
                continue
            out = {t: 1.0 for t in lg.rotation(team) if t != pid and full._sat(t, team, day)}
            o = (odds or {}).get(gid) or {}
            game_odds = None
            if o.get("spread") is not None and o.get("total"):
                home = str(o["teams"]["home"]["id"]) == str(team)
                game_odds = {"spread": float(o["spread"]) * (1 if home else -1), "total": float(o["total"])}
            pr = lg.project(pid, day, out, game_odds, None, (day - 1) in lg.team_games.get(team, {}),
                            opp=full.opponent(team, gid), team=team)
            if not pr:
                continue
            season_avg = avg(list(hist.values()))
            l15 = avg([v for per, v in hist.items() if per >= day - 15]) or season_avg
            rows.append({"actual": impact(actual), "model": impact(pr["line"]), "season": impact(season_avg),
                         "l15": impact(l15)})
    return rows


def report(rows):
    n = len(rows)
    sd = {}
    for c in CATS:
        m = sum(r["actual"][c] for r in rows) / n
        sd[c] = (sum((r["actual"][c] - m) ** 2 for r in rows) / n) ** 0.5
    print(f"{n} player-games")
    print(f"{'':8}" + "".join(f"{c:>7}" for c in CATS + ['MIN']) + "   9-cat")
    for m in ("season", "l15", "model"):
        rmse = {c: (sum((r[m][c] - r["actual"][c]) ** 2 for r in rows) / n) ** 0.5 for c in CATS + ["MIN"]}
        norm = sum((rmse[c] / sd[c]) ** 2 for c in CATS) / len(CATS)
        print(f"{m:8}" + "".join(f"{rmse[c]:7.3f}" for c in CATS + ["MIN"]) + f"   {norm:.4f}")


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    odds = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
    report(run(data, range(int(sys.argv[2]), int(sys.argv[3]) + 1), odds))
