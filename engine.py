import time
from collections import defaultdict
from itertools import product
from typing import Dict, List, Optional

from models import (
    CourseOffering,
    GenerateRequest,
    GenerateResponse,
    TimetableVariant,
)
from rules import (
    Avoid8AMRule,
    BlockedSlotsRule,
    CommutePriorityScorer,
    CreditBoundsRule,
    Cutoff5PMRule,
    DoubleCATRule,
    FacultyTierScorer,
    HardRule,
    ScheduleComfortScorer,
    ScoringRule,
    ZeroClashRule,
    count_double_cats,
)


class TimetableEngine:
    """
    Deterministic 3-Stage Rule Engine:
      Stage 1: Hard Constraint Filtering (Pass/Fail)
      Stage 2: Weighted Scoring (0-100 scale based on goal priority)
      Stage 3: Deterministic Multi-Variant Ranking
    """

    PRIORITY_WEIGHTS = (0.50, 0.30, 0.20)

    def __init__(
        self,
        hard_rules: Optional[List[HardRule]] = None,
        scoring_rules: Optional[List[ScoringRule]] = None,
    ) -> None:
        # Dependency Injection (SOLID: DIP)
        self.hard_rules: List[HardRule] = hard_rules or [
            ZeroClashRule(),
            CreditBoundsRule(),
            BlockedSlotsRule(),
            Avoid8AMRule(),
            Cutoff5PMRule(),
            DoubleCATRule(),
        ]
        self.scoring_rules: Dict[str, ScoringRule] = {
            rule.name: rule
            for rule in (
                scoring_rules
                or [
                    FacultyTierScorer(),
                    ScheduleComfortScorer(),
                    CommutePriorityScorer(),
                ]
            )
        }

    def generate(self, request: GenerateRequest) -> GenerateResponse:
        start_time = time.perf_counter()

        # Group offerings by course_code
        grouped: Dict[str, List[CourseOffering]] = defaultdict(list)
        for offering in request.offerings:
            grouped[offering.course_code].append(offering)

        # Order courses by subject_priority first, then alphabetically for determinism
        ordered_codes: List[str] = []
        for code in request.subject_priority:
            if code in grouped and code not in ordered_codes:
                ordered_codes.append(code)
        for code in sorted(grouped.keys()):
            if code not in ordered_codes:
                ordered_codes.append(code)

        course_buckets = [grouped[code] for code in ordered_codes]

        # Build weight map from user's ranked optimization goals
        weights: Dict[str, float] = {
            goal: self.PRIORITY_WEIGHTS[idx]
            for idx, goal in enumerate(request.goal_priority_order)
        }

        total_evaluated = 0
        valid_candidates = []

        # Evaluate all combinations deterministically
        for combo in product(*course_buckets):
            total_evaluated += 1
            offerings_list = list(combo)

            # STAGE 1: Hard Constraint Filtering
            if not all(
                rule.is_valid(offerings_list, request.constraints)
                for rule in self.hard_rules
            ):
                continue

            # STAGE 2: Weighted Scoring
            breakdown: Dict[str, float] = {}
            total_score = 0.0
            for goal_name, weight in weights.items():
                scorer = self.scoring_rules.get(goal_name)
                if scorer:
                    raw_score = scorer.score(offerings_list)
                    breakdown[goal_name] = raw_score
                    total_score += raw_score * weight

            total_score = round(total_score, 2)
            occupied_slots = sorted(
                {slot for o in offerings_list for slot in o.slots}
            )
            total_credits = round(sum(o.credits for o in offerings_list), 2)

            valid_candidates.append(
                {
                    "total_score": total_score,
                    "total_credits": total_credits,
                    "selected_offerings": offerings_list,
                    "occupied_slots": occupied_slots,
                    "score_breakdown": breakdown,
                    "double_cat_count": count_double_cats(offerings_list),
                }
            )

        # STAGE 3: Deterministic Ranking (Score desc, Credits desc, Slots asc)
        valid_candidates.sort(
            key=lambda x: (
                -x["total_score"],
                -x["total_credits"],
                tuple(x["occupied_slots"]),
            )
        )

        top_variants = [
            TimetableVariant(rank=idx + 1, **candidate)
            for idx, candidate in enumerate(valid_candidates[: request.max_variants])
        ]

        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

        if not top_variants:
            message = (
                "No valid timetable satisfied all hard constraints. "
                "Try relaxing 8 AM, 5 PM, Double-CAT, or credit bounds."
            )
        else:
            message = (
                f"Generated {len(top_variants)} optimal variant(s) "
                f"from {total_evaluated} combinations."
            )

        return GenerateResponse(
            variants=top_variants,
            total_combinations_evaluated=total_evaluated,
            latency_ms=latency_ms,
            message=message,
        )