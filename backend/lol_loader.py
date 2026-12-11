"""GRID LoL Zstandard (.jsonl.zst) streaming ingestion & caching."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import zstandard


def _parse_iso(ts: str | None) -> float | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


@dataclass
class LoLGameRecord:
    series_id: str
    event_name: str
    game_id: str
    game_num: int
    blue_team: str
    red_team: str
    winner_team: str
    winner_side: str
    duration_min: float
    blue_bans: list[str] = field(default_factory=list)
    red_bans: list[str] = field(default_factory=list)
    blue_picks: list[str] = field(default_factory=list)
    red_picks: list[str] = field(default_factory=list)
    blue_rosters: list[str] = field(default_factory=list)
    red_rosters: list[str] = field(default_factory=list)
    first_dragon_team: str = ""
    first_grub_team: str = ""
    first_herald_team: str = ""
    first_baron_team: str = ""
    first_tower_team: str = ""
    dragons_by_team: dict[str, int] = field(default_factory=dict)
    grubs_by_team: dict[str, int] = field(default_factory=dict)
    towers_by_team: dict[str, int] = field(default_factory=dict)


@dataclass
class LoLDatasetStore:
    series_count: int = 0
    games_count: int = 0
    games: list[LoLGameRecord] = field(default_factory=list)
    teams: list[str] = field(default_factory=list)
    champions: list[str] = field(default_factory=list)
    events: list[str] = field(default_factory=list)


TARGET_TOKENS = (
    "series-started-game",
    "game-started-gameClock",
    "team-banned-character",
    "team-picked-character",
    "player-completed-slayDragon",
    "player-completed-slayVoidGrub",
    "player-completed-slayRiftHerald",
    "player-completed-slayBaron",
    "player-destroyed-tower",
    "team-won-game",
)


def load_lol_dataset(data_dir: Path, cache_path: Path | None = None, max_series: int = 20) -> LoLDatasetStore:
    if cache_path and cache_path.exists():
        try:
            payload = json.loads(cache_path.read_text(encoding="utf-8"))
            store = LoLDatasetStore(
                series_count=payload["series_count"],
                games_count=payload["games_count"],
                games=[LoLGameRecord(**g) for g in payload["games"]],
                teams=payload["teams"],
                champions=payload["champions"],
                events=payload["events"],
            )
            if store.games:
                return store
        except Exception:
            pass

    series_csv = data_dir / "lol" / "series.csv"
    if not series_csv.exists():
        return LoLDatasetStore()

    with series_csv.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    available = [r for r in rows if (data_dir / r["file"]).exists()]
    available.sort(key=lambda r: (0 if "Cloud9" in r.get("teams", "") else 1))
    available = available[:max_series]

    dctx = zstandard.ZstdDecompressor()
    store = LoLDatasetStore()
    teams_set: set[str] = set()
    champs_set: set[str] = set()
    events_set: set[str] = set()

    for row in available:
        sid = row["series_id"]
        ev_name = row["event"]
        events_set.add(ev_name)
        grid_path = data_dir / row["file"]

        filtered_lines: list[str] = []
        with grid_path.open("rb") as f:
            with dctx.stream_reader(f) as reader:
                for line in io.TextIOWrapper(reader, encoding="utf-8", errors="ignore"):
                    if any(tok in line for tok in TARGET_TOKENS):
                        filtered_lines.append(line)

        team_names: dict[str, str] = {}
        games_by_id: dict[str, LoLGameRecord] = {}
        current_gid = ""
        game_seq = 0
        clock_start_ts: dict[str, float] = {}

        for line in filtered_lines:
            try:
                wrapper = json.loads(line)
            except json.JSONDecodeError:
                continue
            occ_ts = _parse_iso(wrapper.get("occurredAt"))
            for ev in wrapper.get("events", []):
                etype = ev.get("type", "")
                actor = ev.get("actor", {}) or {}
                state = actor.get("state", {}) or {}
                delta = actor.get("stateDelta", {}) or {}
                target = ev.get("target", {}) or {}

                if etype == "series-started-game":
                    game_seq += 1
                    for t in state.get("teams", []) or []:
                        tid = str(t.get("id", ""))
                        tname = t.get("name", "")
                        if tid and tname:
                            team_names[tid] = tname
                            teams_set.add(tname)
                    glist = delta.get("games", []) or []
                    gid = str(glist[0].get("id", f"{sid}-g{game_seq}")) if glist else f"{sid}-g{game_seq}"
                    current_gid = gid
                    if gid not in games_by_id:
                        games_by_id[gid] = LoLGameRecord(
                            series_id=sid,
                            event_name=ev_name,
                            game_id=gid,
                            game_num=game_seq,
                            blue_team="",
                            red_team="",
                            winner_team="",
                            winner_side="",
                            duration_min=30.0,
                        )

                elif etype == "game-started-gameClock":
                    gid = str(actor.get("id", "") or current_gid)
                    current_gid = gid
                    if gid in games_by_id and occ_ts is not None:
                        clock_start_ts[gid] = occ_ts
                    if state.get("sequenceNumber") and gid in games_by_id:
                        games_by_id[gid].game_num = int(state["sequenceNumber"])

                elif etype in ("team-banned-character", "team-picked-character"):
                    g = games_by_id.get(current_gid)
                    if not g:
                        continue
                    tid = str(actor.get("id", ""))
                    tname = str(state.get("name") or team_names.get(tid, ""))
                    side = str(state.get("side", "")).lower()
                    champ = str((target.get("state") or {}).get("name") or (target.get("stateDelta") or {}).get("name") or "")
                    if not tname or not champ:
                        continue
                    team_names[tid] = tname
                    teams_set.add(tname)
                    champs_set.add(champ)
                    if side == "blue":
                        g.blue_team = tname
                        if not g.blue_rosters:
                            g.blue_rosters = [p.get("name", "") for p in ((state.get("game") or {}).get("players") or []) if p.get("name")]
                    elif side == "red":
                        g.red_team = tname
                        if not g.red_rosters:
                            g.red_rosters = [p.get("name", "") for p in ((state.get("game") or {}).get("players") or []) if p.get("name")]

                    if etype == "team-banned-character":
                        if side == "blue" and champ not in g.blue_bans:
                            g.blue_bans.append(champ)
                        elif side == "red" and champ not in g.red_bans:
                            g.red_bans.append(champ)
                    else:
                        if side == "blue" and champ not in g.blue_picks:
                            g.blue_picks.append(champ)
                        elif side == "red" and champ not in g.red_picks:
                            g.red_picks.append(champ)

                elif etype in (
                    "player-completed-slayDragon",
                    "player-completed-slayVoidGrub",
                    "player-completed-slayRiftHerald",
                    "player-completed-slayBaron",
                    "player-destroyed-tower",
                ):
                    g = games_by_id.get(current_gid)
                    if not g:
                        continue
                    tid = str(state.get("teamId", ""))
                    tname = team_names.get(tid, "")
                    if not tname:
                        continue
                    objs = ((delta.get("game") or {}).get("objectives") or [])
                    is_first = any(bool(o.get("completedFirst")) for o in objs)
                    if etype == "player-completed-slayDragon":
                        g.dragons_by_team[tname] = g.dragons_by_team.get(tname, 0) + 1
                        if is_first and not g.first_dragon_team:
                            g.first_dragon_team = tname
                    elif etype == "player-completed-slayVoidGrub":
                        g.grubs_by_team[tname] = g.grubs_by_team.get(tname, 0) + 1
                        if is_first and not g.first_grub_team:
                            g.first_grub_team = tname
                    elif etype == "player-completed-slayRiftHerald" and not g.first_herald_team:
                        g.first_herald_team = tname
                    elif etype == "player-completed-slayBaron" and not g.first_baron_team:
                        g.first_baron_team = tname
                    elif etype == "player-destroyed-tower":
                        g.towers_by_team[tname] = g.towers_by_team.get(tname, 0) + 1
                        if not g.first_tower_team:
                            g.first_tower_team = tname

                elif etype == "team-won-game":
                    g = games_by_id.get(current_gid)
                    if not g:
                        continue
                    g.winner_team = str(state.get("name") or team_names.get(str(actor.get("id", "")), ""))
                    g.winner_side = str(state.get("side", "")).lower()
                    if occ_ts and current_gid in clock_start_ts:
                        g.duration_min = round(max(12.0, (occ_ts - clock_start_ts[current_gid]) / 60.0), 1)

        for g in games_by_id.values():
            if g.blue_picks or g.red_picks:
                store.games.append(g)
        store.series_count += 1

    store.games_count = len(store.games)
    store.teams = sorted(teams_set)
    store.champions = sorted(champs_set)
    store.events = sorted(events_set)

    if cache_path:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(
            json.dumps(
                {
                    "series_count": store.series_count,
                    "games_count": store.games_count,
                    "games": [asdict(g) for g in store.games],
                    "teams": store.teams,
                    "champions": store.champions,
                    "events": store.events,
                }
            ),
            encoding="utf-8",
        )
    return store
