"""Automated tests for DraftForge LoL analytics and Fearless Draft simulator."""

from backend.analytics import build_lol_dossier, build_team_scouting, simulate_fearless_draft
from backend.lol_loader import LoLDatasetStore, LoLGameRecord


def _sample_store() -> LoLDatasetStore:
    g1 = LoLGameRecord(
        series_id="s1",
        event_name="LCS 2026",
        game_id="g1",
        game_num=1,
        blue_team="Cloud9 Kia",
        red_team="FlyQuest",
        winner_team="Cloud9 Kia",
        winner_side="blue",
        duration_min=31.2,
        blue_bans=["Cassiopeia", "Azir"],
        red_bans=["Ashe"],
        blue_picks=["Rumble", "Sejuani", "Orianna", "Jhin", "Rakan"],
        red_picks=["K'Sante", "Vi", "Syndra", "Lucian", "Alistar"],
        first_dragon_team="Cloud9 Kia",
        first_grub_team="FlyQuest",
        first_tower_team="Cloud9 Kia",
    )
    return LoLDatasetStore(
        series_count=1,
        games_count=1,
        games=[g1],
        teams=["Cloud9 Kia", "FlyQuest"],
        champions=["Rumble", "Sejuani", "Orianna", "Jhin", "Rakan", "K'Sante", "Vi", "Syndra", "Lucian", "Alistar", "Ahri"],
        events=["LCS 2026"],
    )


def test_macro_scouting_and_fearless_simulation():
    store = _sample_store()
    sc = build_team_scouting(store, team="Cloud9 Kia")
    assert sc["games_count"] == 1
    assert sc["blue_winrate"] == 100.0
    assert sc["macro"]["first_dragon_pct"] == 100.0
    assert len(sc["insights"]) >= 3

    sim = simulate_fearless_draft(
        store,
        blue_team="Cloud9 Kia",
        red_team="FlyQuest",
        game_num=2,
        locked_champions=["Rumble", "Sejuani"],
        blue_bans=["Azir"],
        red_bans=[],
        blue_picks=["Orianna"],
        red_picks=["Vi"],
    )
    assert sim["locked_count"] == 2
    assert 25.0 <= sim["blue_win_prob"] <= 75.0
    assert all(r["champion"] not in ("Rumble", "Sejuani", "Orianna", "Vi", "Azir") for r in sim["recommended_picks"])

    dossier = build_lol_dossier(store, "Cloud9 Kia")
    assert "DraftForge LoL" in dossier
