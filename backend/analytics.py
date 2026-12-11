"""LoL Macro Scouting, Fearless Draft Simulation, Winrate Impact & Self-Scouting Engine."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from .lol_loader import LoLDatasetStore, LoLGameRecord


def _team_games(store: LoLDatasetStore, team: str | None = None, side: str | None = None) -> list[LoLGameRecord]:
    out = []
    for g in store.games:
        if team:
            t_low = team.lower()
            if g.blue_team.lower() != t_low and g.red_team.lower() != t_low:
                continue
            if side == "blue" and g.blue_team.lower() != t_low:
                continue
            if side == "red" and g.red_team.lower() != t_low:
                continue
        out.append(g)
    return out


def build_team_scouting(store: LoLDatasetStore, team: str | None = None, side: str | None = None) -> dict[str, Any]:
    games = _team_games(store, team=team, side=side)
    total = len(games)
    if total == 0:
        return {
            "games_count": 0,
            "winrate": 0.0,
            "blue_winrate": 0.0,
            "red_winrate": 0.0,
            "avg_duration_min": 0.0,
            "macro": {},
            "top_picks": [],
            "top_bans_against": [],
            "top_bans_by": [],
            "fearless_shift": [],
            "insights": [],
        }

    wins = 0
    blue_games = 0
    blue_wins = 0
    red_games = 0
    red_wins = 0
    first_drake = 0
    first_grub = 0
    first_herald = 0
    first_baron = 0
    first_tower = 0
    durations = []

    pick_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"picks": 0, "wins": 0, "g1": 0, "g2p": 0})
    bans_against = Counter()
    bans_by = Counter()

    for g in games:
        durations.append(g.duration_min)
        if team:
            is_blue = g.blue_team.lower() == team.lower()
            t_name = g.blue_team if is_blue else g.red_team
            won = g.winner_team.lower() == t_name.lower()
            wins += 1 if won else 0
            if is_blue:
                blue_games += 1
                blue_wins += 1 if won else 0
                picks, b_by, b_ag = g.blue_picks, g.blue_bans, g.red_bans
            else:
                red_games += 1
                red_wins += 1 if won else 0
                picks, b_by, b_ag = g.red_picks, g.red_bans, g.blue_bans

            if g.first_dragon_team.lower() == t_name.lower():
                first_drake += 1
            if g.first_grub_team.lower() == t_name.lower():
                first_grub += 1
            if g.first_herald_team.lower() == t_name.lower():
                first_herald += 1
            if g.first_baron_team.lower() == t_name.lower():
                first_baron += 1
            if g.first_tower_team.lower() == t_name.lower():
                first_tower += 1
        else:
            won_b = g.winner_side == "blue"
            wins += 1 if won_b else 0
            blue_games += 1
            blue_wins += 1 if won_b else 0
            picks = g.blue_picks
            b_by = g.blue_bans
            b_ag = g.red_bans

        for ch in picks:
            pick_stats[ch]["picks"] += 1
            pick_stats[ch]["wins"] += 1 if (team and won) or (not team and g.winner_side == "blue") else 0
            if g.game_num == 1:
                pick_stats[ch]["g1"] += 1
            else:
                pick_stats[ch]["g2p"] += 1
        for ch in b_ag:
            bans_against[ch] += 1
        for ch in b_by:
            bans_by[ch] += 1

    top_picks = [
        {
            "champion": ch,
            "picks": st["picks"],
            "pick_pct": round((st["picks"] / total) * 100, 1),
            "winrate": round((st["wins"] / st["picks"]) * 100, 1) if st["picks"] else 0.0,
            "g1_picks": st["g1"],
            "g2_plus_picks": st["g2p"],
        }
        for ch, st in sorted(pick_stats.items(), key=lambda kv: (kv[1]["picks"], kv[1]["wins"]), reverse=True)[:15]
    ]

    # Fearless Game 1 vs Game 2+ pool breadth
    g1_games = [g for g in games if g.game_num == 1]
    g2_games = [g for g in games if g.game_num == 2]
    g3_games = [g for g in games if g.game_num >= 3]
    fearless_shift = [
        {
            "stage": "Game 1 (Open Pool)",
            "games": len(g1_games),
            "winrate": round(sum(1 for g in g1_games if team and g.winner_team.lower() == team.lower()) / max(1, len(g1_games)) * 100, 1),
            "unique_champs": len({c for g in g1_games for c in (g.blue_picks if team and g.blue_team.lower() == team.lower() else g.red_picks)}),
        },
        {
            "stage": "Game 2 (10 Locked)",
            "games": len(g2_games),
            "winrate": round(sum(1 for g in g2_games if team and g.winner_team.lower() == team.lower()) / max(1, len(g2_games)) * 100, 1),
            "unique_champs": len({c for g in g2_games for c in (g.blue_picks if team and g.blue_team.lower() == team.lower() else g.red_picks)}),
        },
        {
            "stage": "Game 3–5 (Deep Fearless)",
            "games": len(g3_games),
            "winrate": round(sum(1 for g in g3_games if team and g.winner_team.lower() == team.lower()) / max(1, len(g3_games)) * 100, 1),
            "unique_champs": len({c for g in g3_games for c in (g.blue_picks if team and g.blue_team.lower() == team.lower() else g.red_picks)}),
        },
    ]

    insights = _generate_how_to_win(team or "Selected Team", total, top_picks, bans_against, fearless_shift, first_drake, first_grub)

    return {
        "games_count": total,
        "winrate": round((wins / total) * 100, 1),
        "blue_winrate": round((blue_wins / blue_games) * 100, 1) if blue_games else 0.0,
        "red_winrate": round((red_wins / red_games) * 100, 1) if red_games else 0.0,
        "avg_duration_min": round(sum(durations) / len(durations), 1),
        "macro": {
            "first_dragon_pct": round((first_drake / total) * 100, 1),
            "first_grub_pct": round((first_grub / total) * 100, 1),
            "first_herald_pct": round((first_herald / total) * 100, 1),
            "first_baron_pct": round((first_baron / total) * 100, 1),
            "first_tower_pct": round((first_tower / total) * 100, 1),
        },
        "top_picks": top_picks,
        "top_bans_against": [{"champion": c, "count": n, "pct": round((n / total) * 100, 1)} for c, n in bans_against.most_common(10)],
        "top_bans_by": [{"champion": c, "count": n, "pct": round((n / total) * 100, 1)} for c, n in bans_by.most_common(10)],
        "fearless_shift": fearless_shift,
        "insights": insights,
    }


def _generate_how_to_win(
    team: str,
    total: int,
    top_picks: list[dict[str, Any]],
    bans_against: Counter,
    fearless_shift: list[dict[str, Any]],
    first_drake: int,
    first_grub: int,
) -> list[dict[str, Any]]:
    insights: list[dict[str, Any]] = []
    if top_picks:
        p0 = top_picks[0]
        insights.append(
            {
                "priority": "P1 — Target Phase-1 Ban",
                "headline": f"{team} picks {p0['champion']} in {p0['pick_pct']}% of games ({p0['winrate']}% WR). Banning {p0['champion']} in Phase 1 forces off-comfort drafts.",
                "evidence": f"n={p0['picks']}/{total} games • Game 1 picks: {p0['g1_picks']} | Game 2+ Fearless: {p0['g2_plus_picks']}",
            }
        )
    if len(fearless_shift) >= 3 and fearless_shift[2]["games"] > 0:
        g1_wr = fearless_shift[0]["winrate"]
        g3_wr = fearless_shift[2]["winrate"]
        diff = round(g1_wr - g3_wr, 1)
        insights.append(
            {
                "priority": "P1 — Fearless Pool Squeeze",
                "headline": f"{team}'s winrate shifts from {g1_wr}% (Game 1) to {g3_wr}% (Game 3–5 Fearless, {'-' if diff >= 0 else '+'}{abs(diff)}% delta). Prioritize scaling Bo3/Bo5 series pressure.",
                "evidence": f"Game 1 unique champs: {fearless_shift[0]['unique_champs']} vs Game 3–5: {fearless_shift[2]['unique_champs']}",
            }
        )
    drake_pct = round((first_drake / max(1, total)) * 100, 1)
    grub_pct = round((first_grub / max(1, total)) * 100, 1)
    focus = "Voidgrubs / Top-side" if grub_pct >= drake_pct else "Early Dragon / Bot-side"
    insights.append(
        {
            "priority": "P2 — Macro Objective Contest",
            "headline": f"{team} secures First Voidgrubs {grub_pct}% vs First Dragon {drake_pct}%. Contest {focus} at 5:00–6:00 to disrupt their early tempo.",
            "evidence": f"Analyzed across {total} official LCS/LTA games",
        }
    )
    if bans_against:
        b0, cnt = bans_against.most_common(1)[0]
        insights.append(
            {
                "priority": "P2 — Opponents' Respect Ban",
                "headline": f"Opponents ban {b0} against {team} in {round((cnt/total)*100,1)}% of games — expect blue/red phase-1 denial.",
                "evidence": f"Banned {cnt} times across {total} games",
            }
        )
    return insights


def simulate_fearless_draft(
    store: LoLDatasetStore,
    blue_team: str,
    red_team: str,
    game_num: int,
    locked_champions: list[str],
    blue_bans: list[str],
    red_bans: list[str],
    blue_picks: list[str],
    red_picks: list[str],
) -> dict[str, Any]:
    """Compute live winrate impact & counter/comfort recommendations under Fearless Draft rules."""
    champ_wr: dict[str, tuple[int, int]] = defaultdict(lambda: [0, 0])  # [picks, wins]
    for g in store.games:
        for ch in g.blue_picks:
            champ_wr[ch][0] += 1
            champ_wr[ch][1] += 1 if g.winner_side == "blue" else 0
        for ch in g.red_picks:
            champ_wr[ch][0] += 1
            champ_wr[ch][1] += 1 if g.winner_side == "red" else 0

    unavailable = set(locked_champions) | set(blue_bans) | set(red_bans) | set(blue_picks) | set(red_picks)

    def _score_side(picks: list[str], base: float) -> float:
        score = base
        for ch in picks:
            p, w = champ_wr.get(ch, (0, 0))
            if p >= 2:
                wr = w / p
                score += (wr - 0.5) * 18.0
        return score

    b_score = _score_side(blue_picks, 51.2)
    r_score = _score_side(red_picks, 48.8)
    total_s = max(1.0, b_score + r_score)
    blue_prob = round(max(25.0, min(75.0, (b_score / total_s) * 100.0)), 1)
    red_prob = round(100.0 - blue_prob, 1)

    # Top remaining recommendations for Blue & Red
    remaining = []
    for ch in store.champions:
        if ch in unavailable:
            continue
        p, w = champ_wr.get(ch, (0, 0))
        wr = round((w / p) * 100, 1) if p else 50.0
        remaining.append({"champion": ch, "games": p, "winrate": wr})
    remaining.sort(key=lambda x: (x["winrate"], x["games"]), reverse=True)

    return {
        "game_num": game_num,
        "locked_count": len(set(locked_champions)),
        "blue_win_prob": blue_prob,
        "red_win_prob": red_prob,
        "recommended_picks": remaining[:8],
        "unavailable_count": len(unavailable),
    }


def build_lol_dossier(store: LoLDatasetStore, team: str) -> str:
    sc = build_team_scouting(store, team=team)
    lines = [
        f"# DraftForge LoL — Pre-Match Scouting Dossier: {team}",
        "",
        f"- **Games Analyzed:** {sc['games_count']} • **Overall WR:** {sc['winrate']}% (Blue: {sc['blue_winrate']}% | Red: {sc['red_winrate']}%)",
        f"- **Macro Tempo:** Avg {sc['avg_duration_min']} min | First Dragon: {sc['macro'].get('first_dragon_pct',0)}% | First Voidgrubs: {sc['macro'].get('first_grub_pct',0)}% | First Tower: {sc['macro'].get('first_tower_pct',0)}%",
        "",
        "## How To Win — Actionable Draft Insights",
    ]
    for ins in sc["insights"]:
        lines.append(f"- **[{ins['priority']}]** {ins['headline']} *({ins['evidence']})*")
    lines.extend(["", "## Top Comfort Picks"])
    for p in sc["top_picks"][:8]:
        lines.append(f"- **{p['champion']}**: {p['picks']} games ({p['pick_pct']}% pick, {p['winrate']}% WR)")
    return "\n".join(lines)
