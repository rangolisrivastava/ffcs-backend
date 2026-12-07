
# VIT FFCS Master Timetable Engine — Backend

- **Applicant Name:** Rangoli Raj Srivastava
- **Chosen Task:** Task 2 — Build a useful VIT-centric project
- **Frontend Repository:** `repo url`

## API Docs
![FastAPI Swagger Docs](assets/api-docs.png)

## Project Summary
A deterministic Python rule engine and FastAPI backend that helps VIT students generate clash-free FFCS timetables. It evaluates boolean schedule constraints (double-CAT day prevention, 8:00 AM avoidance, 5:00 PM cutoff, long-walk penalties), faculty preference tiers (preferred, backup, excluded), and subject priorities to output a Master Timetable alongside priority-based variants.

## Technology Stack
- **Language:** Python 3.10+
- **API Framework:** FastAPI + Uvicorn
- **Validation:** Pydantic
- **Architecture:** Modular SOLID design (see `TECHNICAL.md` and `RULES_ENGINE.md`)

## Prerequisites
- Python 3.10 or higher
- `pip`

## Setup & Run Commands
```bash
git clone [https://github.com/YOUR_USERNAME/vit-ffcs-backend.git](https://github.com/YOUR_USERNAME/vit-ffcs-backend.git)
cd vit-ffcs-backend
pip install -r requirements.txt
uvicorn api:app --reload --port 8000
```
Once running, open `http://127.0.0.1:8000/docs` for interactive Swagger API documentation.

## Implemented Features
1. **Deterministic Hard-Constraint Filter:** Rejects slot clashes, excluded faculty, and disallowed double-CAT pairings, with automatic subject-priority fallback.
2. **Multi-Variant Weighted Scoring:** Generates a Master Timetable plus Faculty-First, Commute-First, and Comfort-First variants.
3. **Campus Walk-Time Diagnostics:** Flags tight commutes and high-risk sprints between VIT Vellore academic blocks (`PRP`, `SJT`, `TT`, `SMV`, `MB`, `GDN`).

## Verification Steps
1. Start the backend server with `uvicorn api:app --reload --port 8000`.
2. Open `http://127.0.0.1:8000/docs`.
3. Call `GET /api/health` and confirm `{"status": "ok"}`.
4. Send the synthetic sample payload from `DATA_CONTRACT.md` to `POST /api/generate-timetables` and verify the returned Master Timetable and variants.
5. Call `GET /api/walk-time?from_block=PRP&to_block=MB` and confirm `High-Risk Sprint`.

## Known Limitations & Mock Data Notice
- **Mock Data:** Campus walking times and sample course/faculty entries are approximate synthetic mock data.
- **No VTOP Integration:** Does not connect to VTOP or track live FFCS seat counts.
- **Stateless Execution:** All computations run in memory; no database or environment variables are used.

## Documentation Index
- `INTENT.md` — Problem statement and user requirements
- `TECHNICAL.md` — SOLID principles and system architecture
- `RULES_ENGINE.md` — Hard constraints and weighted scoring specification
- `DATA_CONTRACT.md` — Exported API schemas
- `SECURITY.md` — Strict zero-secrets and repository hygiene policy

## Credits
Built individually using Python and FastAPI.