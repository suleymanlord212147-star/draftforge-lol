# DraftForge LoL — Macro Scouting & Fearless Draft Management System

**Built for Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 (Category 2: LoL)**

DraftForge LoL replaces pre-match coaching spreadsheets with an automated **GRID 2025–2026 LoL** macro scouting engine and a live **Bo5 Fearless Draft Simulator** with real-time winrate impact.

## Key Capabilities
1. **Automated Macro Scouting & "How to Win" Insights:** Computes Blue/Red winrate splits, First Dragon / Voidgrubs / Rift Herald / Baron / Tower control, and evidence-backed Phase-1 ban recommendations.
2. **Interactive Fearless Draft Simulator (Game 1 → Game 5):** Locks champions from prior games automatically, recalculates live **Blue vs Red Draft Winrate Impact**, and recommends top remaining Fearless picks.
3. **Cloud9 Kia Self-Scouting & One-Click Draft Dossier:** Audits historical tendencies and exports a clean Markdown pre-match brief.

## JetBrains Tooling
Configured with JetBrains PyCharm / WebStorm `.idea/` files (`.idea/draftforge-lol.iml`, `.idea/runConfigurations/DraftForge_LoL_Backend.xml`).

## Quickstart
```bash
git clone --depth 1 https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git ../grid-starter-data
cd frontend && npm install && npm run build && cd ..
python3 -m venv .venv && .venv/bin/pip install zstandard fastapi uvicorn pydantic pytest httpx
.venv/bin/python -m pytest -v
.venv/bin/python -m backend.main
# Open http://127.0.0.1:8788
```

## License
MIT License — see [LICENSE](LICENSE).
