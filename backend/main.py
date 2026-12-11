"""DraftForge LoL FastAPI application."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .analytics import build_lol_dossier, build_team_scouting, simulate_fearless_draft
from .lol_loader import LoLDatasetStore, load_lol_dataset

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = BASE_DIR.parent / "grid-starter-data"
DATA_DIR = Path(os.environ.get("DRAFTFORGE_DATA_DIR", str(DEFAULT_DATA_DIR)))
CACHE_PATH = BASE_DIR / "data" / "cache" / "parsed_lol.json"

app = FastAPI(title="DraftForge LoL", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_STORE: LoLDatasetStore | None = None


def get_store() -> LoLDatasetStore:
    global _STORE
    if _STORE is None:
        _STORE = load_lol_dataset(DATA_DIR, cache_path=CACHE_PATH, max_series=20)
    return _STORE


class DraftSimRequest(BaseModel):
    blue_team: str = "Cloud9 Kia"
    red_team: str = "FlyQuest"
    game_num: int = 1
    locked_champions: list[str] = []
    blue_bans: list[str] = []
    red_bans: list[str] = []
    blue_picks: list[str] = []
    red_picks: list[str] = []


@app.get("/api/health")
def health() -> dict:
    s = get_store()
    return {
        "status": "ok",
        "series_count": s.series_count,
        "games_count": s.games_count,
        "teams_count": len(s.teams),
        "champions_count": len(s.champions),
    }


@app.get("/api/meta")
def meta() -> dict:
    s = get_store()
    return {
        "teams": s.teams,
        "champions": s.champions,
        "events": s.events,
    }


@app.get("/api/scouting")
def scouting(team: str | None = Query(None), side: str | None = Query(None)) -> dict:
    return build_team_scouting(get_store(), team=team or None, side=side or None)


@app.post("/api/draft/simulate")
def draft_simulate(req: DraftSimRequest) -> dict:
    return simulate_fearless_draft(
        get_store(),
        blue_team=req.blue_team,
        red_team=req.red_team,
        game_num=req.game_num,
        locked_champions=req.locked_champions,
        blue_bans=req.blue_bans,
        red_bans=req.red_bans,
        blue_picks=req.blue_picks,
        red_picks=req.red_picks,
    )


@app.get("/api/dossier", response_class=PlainTextResponse)
def dossier(team: str = Query("Cloud9 Kia")) -> str:
    return build_lol_dossier(get_store(), team)


DIST_DIR = BASE_DIR / "frontend" / "dist"
if DIST_DIR.exists():
    app.mount("/", StaticFiles(directory=str(DIST_DIR), html=True), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8788, reload=False)
