"""Game-level expected stats for NBA players: what a player should produce in ONE game.

    expected stat = chance he plays x expected minutes x per-minute rate x game environment

- Minutes: his recent minutes (recency weighted), first removing the boost he got in games where
  rotation teammates sat, then adding the boost from teammates expected to sit THIS game (each
  absent teammate's minutes go mostly to players at nearby positions), with blowout risk from the
  point spread (starters sit late in lopsided games, the bench plays more).
- Rates: per-minute volume (shots, free throws, assists, rebounds, steals, blocks, turnovers) from
  recent games, shrunk toward his season rate (steals and blocks need more evidence than shots).
  Teammates sitting change his minutes, not his per-minute rates: the backtest found per-minute
  usage bumps made predictions worse. Shooting percentages are attempts-weighted and shrunk toward
  his season, then the league.
- Environment: expected possessions (both teams' pace), the opponent's defense per category
  (what it allows per 100 possessions, shrunk toward average), and the Vegas implied team total
  when there's a line. Everything is relative to the games his rates came from.
- Chance of playing: injury status, and his own history of resting on back-to-backs.

Pure functions on ESPN's public player feed (per-game stat splits); no network. Tunables below were
fit by backtesting on the season's games (``tests/tools/backtest_nbaproj.py``). What the backtest
found: teammates' absences matter through minutes, not per-minute usage; recent form helps only
when shrunk toward the season (last-15-day averages alone are worse than the season's); opponent
pace/defense help a little; Vegas lines and blowout risk barely move single-game accuracy."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Callable

# ---- tunables (backtested) ---------------------------------------------------------------
DECAY = 0.92             # weight of a game k team-games ago: DECAY**k
WINDOW = 20              # team games of history used for minutes and recent rates
ROTATION_MIN = 12.0      # minutes per game to count as a rotation player
ABSORB = 0.5             # share of an absent player's minutes that go to the modeled rotation
RATE_PRIOR_MIN = {"FGA": 150, "3PA": 220, "FTA": 260, "AST": 200, "TO": 260, "REB": 180, "OREB": 300,
                  "STL": 450, "BLK": 400}
PCT_PRIOR_ATT = {"FG": 120, "FT": 60, "3P": 220}   # attempts of prior weight for shooting percentages
DEFENSE_SHRINK = 0.5     # opponent defense factors: halfway between what he allows and average
VEGAS_WEIGHT = 0.6       # how far toward the Vegas implied team total scoring volume moves
BLOWOUT = 0.008          # minutes change per point of spread beyond 6 (starters lose, bench gains)
B2B_MINUTES = 0.98       # second night of a back-to-back
PLAY_CHANCE = {"OUT": 0.0, "INJURY_RESERVE": 0.0, "SUSPENSION": 0.0, "DOUBTFUL": 0.2, "QUESTIONABLE": 0.5,
               "GAME_TIME_DECISION": 0.55, "DAY_TO_DAY": 0.7, "PROBABLE": 0.92}
RECOVERY = 0.35          # each day further out, a questionable player's chance closes this share of the gap to 1
OUT_DAYS = 2             # an OUT player is assumed out this many days, then recovers like a doubtful one
PCT_PARTS = (("FG", "FGM", "FGA"), ("FT", "FTM", "FTA"), ("3P", "3PM", "3PA"))
VOLUME = ["FGA", "3PA", "FTA", "AST", "TO", "REB", "OREB", "STL", "BLK"]
NEEDED = ["MIN", "PTS", "FGM", "FGA", "3PM", "3PA", "FTM", "FTA", "AST", "TO", "REB", "OREB", "STL", "BLK"]
# opponent factor for each volume stat: which of the opponent's allowed numbers to use
DEF_KEY = {"FGA": "FGA", "3PA": "3PA", "FTA": "FTA", "AST": "AST", "TO": "TO", "REB": "REB", "OREB": "OREB",
           "STL": "TO", "BLK": "BLK"}


def status_chance(status: str | None, days_ahead: int = 0) -> float:
    """Chance he plays a game ``days_ahead`` days from today, from today's injury status. Day-to-day
    tags fade with time; OUT holds for OUT_DAYS (ESPN keeps long injuries on OUT or IR)."""
    status = status or ""
    if status in ("INJURY_RESERVE", "SUSPENSION"):
        return 0.0
    if status == "OUT":
        if days_ahead < OUT_DAYS:
            return 0.0
        base, days_ahead = PLAY_CHANCE["DOUBTFUL"], days_ahead - OUT_DAYS
    else:
        base = PLAY_CHANCE.get(status, 1.0)
    return 1.0 - (1.0 - base) * (1.0 - RECOVERY) ** max(0, days_ahead)


def _sim(a: int | None, b: int | None) -> float:
    """Position closeness (ESPN default positions 1 PG .. 5 C) for sharing an absent player's minutes."""
    if not a or not b or a > 5 or b > 5:
        return 0.6
    return (1.0, 0.7, 0.35, 0.15, 0.1)[abs(a - b)]


def poss(t: dict) -> float:
    return t.get("FGA", 0.0) + 0.44 * t.get("FTA", 0.0) - t.get("OREB", 0.0) + t.get("TO", 0.0)


class NbaLeague:
    """Every player's game log, team box scores, pace and defense, as of a scoring period."""

    def __init__(self, players_raw: list[dict], stat_name: Callable[[str], str], season: int,
                 before: int | None = None):
        self.season = season
        self.players: dict[int, dict] = {}
        self.team_games: dict[int, dict[int, str]] = defaultdict(dict)     # team -> {period: game id}
        self.game_teams: dict[str, set] = defaultdict(set)
        box: dict[tuple, dict] = defaultdict(lambda: defaultdict(float))  # (team, game) -> totals
        for raw in players_raw:
            p = raw.get("player", raw)
            pid = p.get("id")
            if pid is None:
                continue
            games = {}
            for s in p.get("stats") or []:
                if s.get("statSourceId") != 0 or s.get("statSplitTypeId") != 5 or s.get("seasonId") != season:
                    continue
                per = s.get("scoringPeriodId")
                if per is None or (before is not None and per >= before):
                    continue
                team, gid = s.get("proTeamId"), str(s.get("externalId") or f"{s.get('proTeamId')}-{per}")
                line = {stat_name(k): float(v or 0.0) for k, v in (s.get("stats") or {}).items()}
                line = {k: line.get(k, 0.0) for k in NEEDED} if line.get("MIN", 0.0) > 0 else None
                games[per] = (team, gid, line)
                self.team_games[team][per] = gid
                self.game_teams[gid].add(team)
                if line:
                    for k in NEEDED:
                        box[(team, gid)][k] += line[k]
            self.players[pid] = {"id": pid, "name": p.get("fullName"), "pos": p.get("defaultPositionId"),
                                 "team": p.get("proTeamId"), "games": games}
        self.box = {k: dict(v) for k, v in box.items()}
        self._profiles: dict = {}
        self._base: dict = {}
        self._rot: dict = {}
        self._hist: dict = {}
        self._league = self._league_rates()

    # ---- teams -------------------------------------------------------------------------
    def opponent(self, team: int, gid: str) -> int | None:
        return next((t for t in self.game_teams.get(gid, ()) if t != team), None)

    def _league_rates(self) -> dict:
        tot, n = defaultdict(float), 0.0
        for (team, gid), b in self.box.items():
            p = poss(b)
            if p <= 0:
                continue
            n += p
            for k, v in b.items():
                tot[k] += v
        return {k: v / n * 100 for k, v in tot.items()} | {"poss": (n / max(len(self.box), 1))}

    def profile(self, team: int) -> dict:
        """Pace (possessions per game) and what the team allows per 100 opponent possessions."""
        if team in self._profiles:
            return self._profiles[team]
        gids = [g for _, g in sorted(self.team_games.get(team, {}).items())][-WINDOW:]
        own, allowed, poss_own, poss_opp, pts = [], defaultdict(float), 0.0, 0.0, 0.0
        n = 0
        for gid in gids:
            b = self.box.get((team, gid))
            opp = self.opponent(team, gid)
            ob = self.box.get((opp, gid)) if opp is not None else None
            if not b or not ob:
                continue
            n += 1
            game_poss = (poss(b) + poss(ob)) / 2
            own.append(game_poss)
            poss_opp += poss(ob)
            pts += b.get("PTS", 0.0)
            for k, v in ob.items():
                allowed[k] += v
        lg = self._league
        prof = {"pace": (sum(own) / n) if n else lg["poss"], "pts": (pts / n) if n else None, "games": n,
                "pts_per_poss": (pts / sum(own)) if n and sum(own) else lg.get("PTS", 110) / 100}
        d = {}
        for k in set(DEF_KEY.values()) | {"FGM", "3PM", "FTM", "PTS"}:
            raw = (allowed[k] / poss_opp * 100 / lg[k]) if poss_opp and lg.get(k) else 1.0
            d[k] = 1 + DEFENSE_SHRINK * (raw - 1) * min(1.0, n / 10)
        fg_raw = ((allowed["FGM"] / allowed["FGA"]) / (lg["FGM"] / lg["FGA"])) if allowed["FGA"] and lg.get("FGA") else 1.0
        d["FG%"] = 1 + DEFENSE_SHRINK * (fg_raw - 1) * min(1.0, n / 10)
        prof["allow"] = d
        self._profiles[team] = prof
        return prof

    # ---- players -----------------------------------------------------------------------
    def recent(self, pid: int, team: int | None = None) -> list[tuple[int, str, dict | None, int]]:
        """His last WINDOW team games as (period, game id, line or None if he sat, games ago)."""
        p = self.players.get(pid)
        if not p:
            return []
        team = team or self.current_team(pid)
        rows = [(per, g[1], g[2]) for per, g in sorted(p["games"].items()) if g[0] == team][-WINDOW:]
        return [(per, gid, line, len(rows) - 1 - i) for i, (per, gid, line) in enumerate(rows)]

    def current_team(self, pid: int) -> int | None:
        p = self.players.get(pid)
        if not p or not p["games"]:
            return p and p.get("team")
        return p["games"][max(p["games"])][0]

    def base_minutes(self, pid: int) -> tuple[float, int]:
        """Recency-weighted minutes in games he played, and how many of his team's last 10 he played."""
        if pid in self._base:
            return self._base[pid]
        rows = self.recent(pid)
        num = den = 0.0
        for _, _, line, ago in rows:
            if line:
                w = DECAY ** ago
                num += w * line["MIN"]
                den += w
        played10 = sum(1 for _, _, line, ago in rows if line and ago < 10)
        if den == 0:   # nothing recent: whole-season average if he has one
            allg = [g[2] for g in self.players.get(pid, {}).get("games", {}).values() if g[2]]
            out = ((sum(g["MIN"] for g in allg) / len(allg)) if allg else 0.0, 0)
        else:
            out = (num / den, played10)
        self._base[pid] = out
        return out

    def rotation(self, team: int) -> list[int]:
        """Players who matter for minutes: ROTATION_MIN+ when they play, and part of the team lately or
        established earlier this season (so a starter coming back from injury counts)."""
        if team in self._rot:
            return self._rot[team]
        out = []
        for pid, p in self.players.items():
            if self.current_team(pid) != team:
                continue
            m, played10 = self.base_minutes(pid)
            gp = sum(1 for g in p["games"].values() if g[2] and g[0] == team)
            if m >= ROTATION_MIN and (played10 >= 2 or gp >= 8):
                out.append(pid)
        self._rot[team] = out
        return out

    def boost(self, pid: int, team: int, out_prob: dict[int, float]) -> float:
        """Extra minutes he gets when the teammates in ``out_prob`` ({player id: chance he sits}) are out:
        each absent player's minutes go mostly to healthy rotation players at nearby positions."""
        rot = [r for r in self.rotation(team) if r != pid]
        my_min = self.base_minutes(pid)[0]
        extra = 0.0
        for t, q in out_prob.items():
            if q <= 0 or t == pid or t not in rot:
                continue
            t_min = self.base_minutes(t)[0]
            pos_t = self.players[t]["pos"]

            def weight(r):
                m = self.base_minutes(r)[0]
                return _sim(self.players[r]["pos"], pos_t) * math.sqrt(max(m, 1.0)) * max(0.1, (40.0 - m) / 20.0)

            healthy = [r for r in rot if r != t and out_prob.get(r, 0.0) < 0.5]
            total_w = sum(weight(r) for r in healthy) + weight(pid)
            if total_w > 0:
                extra += q * ABSORB * t_min * weight(pid) / total_w
        return min(extra, max(0.0, 42.0 - my_min))

    def history(self, pid: int, team: int) -> dict | None:
        """His minutes and per-minute rates with past teammate absences and game environments taken
        out, so they can be re-applied for any upcoming game. Cached per player."""
        key = (pid, team)
        if key in self._hist:
            return self._hist[key]
        p = self.players.get(pid)
        season_games = [g[2] for g in p["games"].values() if g[2]] if p else []
        if not season_games:
            self._hist[key] = None
            return None
        rot = self.rotation(team)
        played = [r for r in self.recent(pid, team) if r[2]]

        # season priors: per-minute volume and shooting
        smin = sum(g["MIN"] for g in season_games)
        prior = {k: sum(g[k] for g in season_games) / smin if smin else 0.0 for k in VOLUME}
        lg = self._league
        prior_pct = {}
        for tag, mk, at in PCT_PARTS:
            s_m, s_a = sum(g[mk] for g in season_games), sum(g[at] for g in season_games)
            lg_pct = lg[mk] / lg[at] if lg.get(at) else 0.0
            prior_pct[tag] = (s_m + PCT_PRIOR_ATT[tag] * lg_pct) / (s_a + PCT_PRIOR_ATT[tag])

        my_prof = self.profile(team)
        w_min = w_sum = 0.0
        vol_num, vol_den = defaultdict(float), defaultdict(float)
        pct_num, pct_den = defaultdict(float), defaultdict(float)
        fg_def = fg_n = 0.0
        sat_games = 0
        for per, gid, line, ago in played:
            w = DECAY ** ago
            sat = {t: 1.0 for t in rot if t != pid and self._sat(t, team, per)}
            sat_games += bool(sat) and ago < 10
            w_min += w * (line["MIN"] - self.boost(pid, team, sat))
            w_sum += w
            opp_g = self.opponent(team, gid)
            ob, mb = self.box.get((opp_g, gid)), self.box.get((team, gid))
            g_poss = (poss(ob) + poss(mb)) / 2 if ob and mb else my_prof["pace"]
            pace_f = g_poss / my_prof["pace"] if my_prof["pace"] else 1.0
            oprof = self.profile(opp_g) if opp_g is not None else None
            for k in VOLUME:
                f = pace_f * (oprof["allow"].get(DEF_KEY[k], 1.0) if oprof else 1.0)
                vol_num[k] += w * line[k] / f
                vol_den[k] += w * line["MIN"]
            for tag, mk, at in PCT_PARTS:
                pct_num[tag] += w * line[mk]
                pct_den[tag] += w * line[at]
            if oprof:
                fg_def += w * oprof["allow"].get("FG%", 1.0)
                fg_n += w
        out = {
            "base_minutes": (w_min / w_sum) if w_sum else self.base_minutes(pid)[0],
            "rate": {k: (RATE_PRIOR_MIN[k] * prior[k] + vol_num[k]) / (RATE_PRIOR_MIN[k] + vol_den[k]) for k in VOLUME},
            "pct": {tag: (PCT_PRIOR_ATT[tag] * prior_pct[tag] + pct_num[tag]) / (PCT_PRIOR_ATT[tag] + pct_den[tag])
                    for tag in prior_pct},
            "fg_def": (fg_def / fg_n) if fg_n else 1.0,
            "recent_games": sum(1 for r in played if r[3] < 10),
            "season_games": len(season_games),
        }
        self._hist[key] = out
        return out

    def project(self, pid: int, period: int, out_prob: dict[int, float] | None = None, odds: dict | None = None,
                status: str | None = None, back_to_back: bool = False, opp: int | None = None,
                team: int | None = None, days_ahead: int = 0) -> dict | None:
        """Expected line for his game on ``period`` (``team`` vs ``opp``; defaults: his current team and the
        opponent on that day if it's in the log). ``out_prob``: teammates' chances of sitting this game;
        ``odds``: {"spread": his team's spread (negative = favored), "total": game total};
        ``status``: his injury status; ``days_ahead``: how far off the game is (injury statuses fade)."""
        team = team or self.current_team(pid)
        h = self.history(pid, team) if team is not None else None
        if not h:
            return None
        out_prob = out_prob or {}
        rot = self.rotation(team)
        lg = self._league
        my_prof = self.profile(team)
        base_min = h["base_minutes"]
        b_min = self.boost(pid, team, {t: q for t, q in out_prob.items() if t in rot})
        minutes = base_min + b_min
        notes = {}
        if b_min > 0.3:
            notes["extra_minutes_from_teammates_out"] = round(b_min, 1)
            names = [self.players[t]["name"] for t, q in sorted(out_prob.items(), key=lambda x: -x[1])
                     if t in rot and t != pid and q >= 0.5]
            if names:
                notes["teammates_out"] = names[:4]
        if odds and odds.get("spread") is not None:
            gap = max(0.0, abs(float(odds["spread"])) - 6.0)
            if gap and base_min >= 28:
                minutes *= 1 - BLOWOUT * gap
                notes["blowout_risk"] = f"spread {odds['spread']:+g}"
            elif gap and base_min < 18:
                minutes *= 1 + BLOWOUT * gap
        if back_to_back:
            minutes *= B2B_MINUTES
            notes["back_to_back"] = True
        minutes = max(0.0, min(minutes, 44.0))

        if opp is None:
            gid = self.team_games.get(team, {}).get(period)
            opp = self.opponent(team, gid) if gid else None
        oprof = self.profile(opp) if opp is not None else None
        pace_f = 1.0
        if oprof and my_prof["pace"]:
            exp_poss = my_prof["pace"] * oprof["pace"] / lg["poss"] if lg.get("poss") else my_prof["pace"]
            pace_f = exp_poss / my_prof["pace"]
        vegas = 1.0
        if odds and odds.get("total") and odds.get("spread") is not None and oprof:
            implied = (float(odds["total"]) - float(odds["spread"])) / 2
            model_pts = my_prof["pts_per_poss"] * my_prof["pace"] * pace_f * oprof["allow"].get("PTS", 1.0)
            if model_pts > 0:
                vegas = (implied / model_pts) ** VEGAS_WEIGHT
                notes["vegas_team_total"] = round(implied, 1)
        line = {"MIN": minutes}
        for k in VOLUME:
            f = pace_f * (oprof["allow"].get(DEF_KEY[k], 1.0) if oprof else 1.0)
            if k in ("FGA", "3PA", "FTA", "AST"):
                f *= vegas
            line[k] = minutes * h["rate"][k] * f
        fg_adj = (oprof["allow"].get("FG%", 1.0) / h["fg_def"]) if oprof else 1.0
        line["FGM"] = line["FGA"] * min(0.8, h["pct"]["FG"] * fg_adj)
        line["3PA"] = min(line["3PA"], line["FGA"])
        line["3PM"] = line["3PA"] * h["pct"]["3P"]
        line["FTM"] = line["FTA"] * h["pct"]["FT"]
        line["PTS"] = 2 * line["FGM"] + line["3PM"] + line["FTM"]
        chance = status_chance(status, days_ahead)
        if back_to_back and chance > 0:
            chance *= self.b2b_play_rate(pid)
        if oprof:
            notes["opponent_pace"] = round(pace_f, 3)
        return {"line": line, "minutes": minutes, "play_chance": chance, "base_minutes": base_min,
                "opponent": opp, "notes": notes, "rates": h["rate"], "pct": h["pct"]}

    def _sat(self, pid: int, team: int, period: int) -> bool:
        g = self.players.get(pid, {}).get("games", {}).get(period)
        return bool(g) and g[0] == team and g[2] is None

    def b2b_play_rate(self, pid: int) -> float:
        """How often he plays the second night of a back-to-back when he played the first (shrunk)."""
        p = self.players.get(pid)
        if not p:
            return 1.0
        games = sorted(p["games"].items())
        n = rest = 0
        for (per1, g1), (per2, g2) in zip(games, games[1:]):
            if per2 == per1 + 1 and g1[2] is not None and g1[0] == g2[0]:
                n += 1
                rest += g2[2] is None
        return 1.0 - (rest + 0.15) / (n + 3.0)


def line_with_chance(proj: dict) -> dict[str, float]:
    """Expected stats counting the chance he doesn't play."""
    q = proj["play_chance"]
    return {k: q * v for k, v in proj["line"].items()}


SILENT_ABSENCE = 3       # a healthy-tagged rotation player who sat his team's last 3 games...
SILENT_OUT = 0.5         # ...is assumed this likely to sit again (unlisted injury, rest, trade)


class GameLines:
    """Expected lines for upcoming games, built on first use and memoized.

    ``load_logs()`` returns ESPN's public player feed with per-game splits (None or an exception means
    unavailable: callers then fall back to season averages); ``game(pro_team, period)`` returns
    {"opp_id": ...} or None; ``today`` is today's scoring period. Teammates' chances of sitting come
    from their injury status in the feed, faded for games further out."""

    def __init__(self, load_logs: Callable[[], list | None], stat_name: Callable[[str], str], season: int,
                 game: Callable[[int, int], dict | None], today: int):
        self._load, self._stat, self.season, self._game, self.today = load_logs, stat_name, season, game, today
        self._league: NbaLeague | None = None
        self._tried = False
        self._status: dict[int, str | None] = {}
        self._memo: dict = {}
        self.error: str | None = None

    @property
    def league(self) -> NbaLeague | None:
        if not self._tried:
            self._tried = True
            try:
                raw = self._load()
            except Exception as e:   # outside data must never break a tool
                raw, self.error = None, f"{type(e).__name__}: {e}"
            if raw:
                self._league = NbaLeague(raw, self._stat, self.season)
                for r in raw:
                    p = r.get("player", r)
                    self._status[p.get("id")] = p.get("injuryStatus")
            elif not self.error:
                self.error = "ESPN's player game logs were unavailable"
        return self._league

    @property
    def available(self) -> bool:
        return self.league is not None

    def sit_chance(self, pid: int, team: int, days_ahead: int) -> float:
        lg = self._league
        status = self._status.get(pid)
        q = 1.0 - status_chance(None if status == "ACTIVE" else status, days_ahead)
        if q == 0.0 and lg is not None:
            recent = [line for _, _, line, ago in lg.recent(pid, team) if ago < SILENT_ABSENCE]
            if len(recent) == SILENT_ABSENCE and all(line is None for line in recent):
                q = SILENT_OUT
        return q

    def get(self, pid: int, period: int, team: int | None = None, status: str | None = None) -> dict | None:
        """Projection for his game on ``period`` (see ``NbaLeague.project``), or None when he has no game
        that day or no history. ``status``: his injury status in the fantasy league (None = healthy)."""
        key = (pid, period, team, status)
        if key in self._memo:
            return self._memo[key]
        lg = self.league
        out = None
        if lg is not None:
            team = team or lg.current_team(pid)
            g = self._game(team, period) if team is not None else None
            if g:
                ahead = max(0, period - self.today)
                out_prob = {t: self.sit_chance(t, team, ahead) for t in lg.rotation(team) if t != pid}
                b2b = self._game(team, period - 1) is not None
                out = lg.project(pid, period, out_prob, None, status, b2b, opp=g.get("opp_id"), team=team,
                                 days_ahead=ahead)
        self._memo[key] = out
        return out
