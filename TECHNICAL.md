# Technical Architecture & Engineering Principles

## 1. Core Approach: Deterministic Rule Engine
This system uses a **deterministic rule engine** rather than probabilistic or heuristic guesswork:
- **Reproducible:** Identical inputs and weights always produce the exact same timetables and scores.
- **Explainable:** Every rejected schedule or score adjustment maps directly to an explicit rule.
- **Two-Stage Execution:**
  1. **Hard Constraint Filter:** Discards invalid combinations (slot clashes, excluded faculty, disallowed double-CAT pairs).
  2. **Deterministic Scoring Engine:** Scores valid schedules using weighted criteria to produce the Master Timetable and priority variants.

## 2. Two-Repository Decoupled Architecture
- **Backend (`vit-ffcs-backend`):** Python 3.10+, FastAPI, Uvicorn, Pydantic. Owns all data models, rule evaluations, combinatorial solving, and exported HTTP API endpoints.
- **Frontend (`vit-ffcs-ui`):** Python 3.10+, Streamlit, Requests. Collects user preferences and renders results by calling the exported Backend API. Contains zero scheduling business logic.

## 3. SOLID Principles Mapping

| Principle | Implementation in `vit-ffcs-backend` |
| :--- | :--- |
| **S — Single Responsibility Principle (SRP)** | Each module has one dedicated job: `models.py` (schemas & campus constants), `rules.py` (individual hard and scoring rules), `engine.py` (solver & variant builder), and `api.py` (exported HTTP interface). |
| **O — Open/Closed Principle (OCP)** | New rules (such as lab-slot or lunch-gap rules) can be added as new subclasses in `rules.py` without altering the core solver loop in `engine.py`. |
| **L — Liskov Substitution Principle (LSP)** | Every hard constraint inherits from `BaseHardRule` and every scoring rule inherits from `BaseScoringRule`. Any rule subclass can be substituted into the engine's rule collections without breaking execution. |
| **I — Interface Segregation Principle (ISP)** | Binary validation (`validate(schedule, request) -> bool`) is separated from numerical scoring (`score(schedule, request) -> float`) so pass/fail rules are never forced to implement scoring methods. |
| **D — Dependency Inversion Principle (DIP)** | `TimetableEngine` depends on abstract base classes (`BaseHardRule`, `BaseScoringRule`) and injected configuration maps (`SLOT_MAP`, `WALK_TIMES`) rather than concrete implementations or UI frameworks. |

## 4. Exported Backend API Endpoints
Defined in `api.py`:
- `GET /api/health` — Returns service availability status.
- `POST /api/generate-timetables` — Accepts validated JSON preferences/offerings and returns the Master Timetable, priority variants, and diagnostics.
- `GET /api/walk-time` — Accepts `from_block` and `to_block` query parameters and returns estimated walk time and commute risk level.

## 5. Clean Code & Security Standards
- **Self-Documenting Code:** Explicit function, class, and variable names replace unnecessary inline comments.
- **Zero Environment Variables / Secrets:** No `.env` files, credentials, or external databases are used (see `SECURITY.md`).