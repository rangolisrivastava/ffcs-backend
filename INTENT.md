# Project Intent — VIT FFCS Master Timetable Engine

## 1. Problem Statement
During VIT's Fully Flexible Credit System (FFCS) registration, students must manually balance competing scheduling constraints under tight time pressure:
- **Slot Clashes:** Preventing overlapping theory or lab slots across selected courses.
- **Double-CAT Exam Days:** Avoiding complementary slot pairings (such as `A1` + `A2`) that schedule two Continuous Assessment Tests (CATs) on the same day.
- **Faculty Preferences:** Prioritizing preferred faculty, maintaining backup faculty with their respective slots, and avoiding excluded faculty.
- **Daily Schedule Comfort:** Avoiding 8:00 AM classes or post-5:00 PM slots that interfere with campus outings and evening routines.
- **Campus Commute Fatigue:** Preventing tight back-to-back walks between distant academic blocks (e.g., PRP to Main Building).

Static FFCS timetable visualizers only display manually chosen grids; they do not evaluate trade-offs or generate prioritized alternatives when constraints conflict.

## 2. Target Users
- **VIT Vellore Students** planning primary and backup FFCS schedules prior to course registration.

## 3. Core User Inputs
1. **Course & Faculty Offerings:** User-entered courses paired with faculty names, faculty preference tiers (`preferred`, `backup`, `neutral`), FFCS slots, and academic blocks.
2. **Boolean Constraints:**
   - `allow_double_cat_day`: Whether paired slots (e.g., `A1` + `A2`) resulting in two CATs in one day are permitted.
   - `avoid_8am_classes`: Whether 8:00 AM slots should be penalized.
   - `end_by_5pm`: Whether classes ending after 5:00 PM should be penalized.
   - `avoid_long_walks`: Whether consecutive classes across distant academic blocks should be penalized and flagged.
3. **Priority Lists & Preferences:**
   - **Subject Priority:** Ordered list of course codes determining which subjects to retain if a slot clash forces a fallback.
   - **Excluded Faculty List:** Faculty members to omit from all generated schedules.
   - **Slot Preference:** `morning`, `afternoon`, or `balanced`.
   - **Primary Optimization Goal:** `faculty`, `slots`, or `building`.

## 4. Expected Outputs
- **Master Timetable:** The highest-scoring valid timetable tailored to the user's primary optimization goal.
- **Priority Variants (Up to 3 Options):** Alternative valid timetables optimizing for **Faculty-First**, **Commute-First**, and **Comfort-First** trade-offs.
- **Diagnostics:** Explicit walk-time warnings and any dropped subjects logged if hard constraints conflict.

## 5. Scope & Non-Goals
- **In Scope:** Deterministic hard-constraint filtering, weighted scoring, multi-variant timetable generation, and walk-time diagnostics using synthetic mock data or user-entered session data.
- **Out of Scope:** VTOP integration, web scraping, live seat-count polling, user authentication, or persistent storage of personal student data.