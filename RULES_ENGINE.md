# Deterministic Rule Engine Specification

The engine processes candidate timetables sequentially through three deterministic stages.

## Stage 1: Hard Constraints (Pass / Fail)
Any candidate schedule violating an active hard rule is immediately rejected:
1. **Zero Slot Clash (`NoSlotClashRule`):** No two selected courses may share any overlapping `(day, period)` cell in `SLOT_MAP`.
2. **Excluded Faculty Filter (`ExcludedFacultyRule`):** Any offering whose faculty appears in `excluded_faculty` (case-insensitive) is rejected.
3. **Double-CAT Day Prevention (`DoubleCatRule`):** When `allow_double_cat_day` is `false`, complementary slot pairs (`A1`+`A2`, `B1`+`B2`, `C1`+`C2`, `D1`+`D2`, `E1`+`E2`, `F1`+`F2`, `G1`+`G2`) are rejected.
4. **Subject Priority Fallback:** If zero valid schedules exist for all requested subjects, the engine drops the lowest-priority subject from `subject_priority` and re-runs until a valid schedule is found, recording dropped subjects explicitly.

## Stage 2: Weighted Scoring Rules
Every valid schedule begins at a base score of `100.0` and is adjusted across three independent scoring rules:

- **Faculty Preference Rule (`FacultyScoringRule`):**
  - `preferred` tier: `+25` points per course
  - `backup` tier: `+10` points per course
  - `neutral` tier: `0` points
- **Slot Comfort Rule (`SlotComfortScoringRule`):**
  - Matches `slot_preference` (`morning` or `afternoon`): `+15` points per matching course (`balanced` awards `+15` if both morning and afternoon slots are present)
  - `avoid_8am_classes == true` and slot is in `EIGHT_AM_SLOTS`: `-20` points per course
  - `end_by_5pm == true` and slot is in `POST_5PM_SLOTS`: `-20` points per course
- **Building & Commute Rule (`CommuteScoringRule`):**
  - Consecutive classes in the same block: `+10` points
  - `avoid_long_walks == true` and consecutive walk is `8–10 mins`: `-10` points (`Tight Commute`)
  - `avoid_long_walks == true` and consecutive walk is `11+ mins`: `-25` points (`High-Risk Sprint`)

## Stage 3: Multi-Variant Generation
Using deterministic weight multipliers `(faculty_w, slot_w, commute_w)`, the engine selects:
1. **Master Timetable:** Applies a `2.0x` multiplier to the user's chosen `primary_priority`.
2. **Faculty-First Variant:** Weights `(2.0, 1.0, 1.0)`.
3. **Commute-First Variant:** Weights `(1.0, 1.0, 2.0)`.
4. **Comfort-First Variant:** Weights `(1.0, 2.0, 1.0)`.