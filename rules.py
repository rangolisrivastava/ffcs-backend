from abc import ABC, abstractmethod
from collections import defaultdict
from typing import Dict, List, Set, Tuple

from models import CourseOffering, HardConstraints

# ---------------------------------------------------------------------------
# VIT Slot-to-Time-Block Mapping: (Day, Period Index)
# Period indices:
# 0: 08:00-08:50 | 1: 09:00-09:50 | 2: 10:00-10:50 | 3: 11:00-11:50 | 4: 12:00-12:50
# 5: 14:00-14:50 | 6: 15:00-15:50 | 7: 16:00-16:50 | 8: 17:00-17:50 | 9: 18:00-18:50
# ---------------------------------------------------------------------------
SLOT_TIME_BLOCKS: Dict[str, List[Tuple[str, int]]] = {
    # Morning Theory Slots
    "A1": [("MON", 0), ("WED", 1)],
    "TA1": [("FRI", 2)],
    "B1": [("TUE", 0), ("THU", 1)],
    "TB1": [("MON", 2)],
    "C1": [("WED", 0), ("FRI", 1)],
    "TC1": [("TUE", 2)],
    "D1": [("THU", 0), ("MON", 1)],
    "TD1": [("WED", 2)],
    "E1": [("FRI", 0), ("TUE", 1)],
    "TE1": [("THU", 2)],
    "F1": [("MON", 3), ("WED", 3)],
    "TF1": [("FRI", 3)],
    "G1": [("TUE", 3), ("THU", 3)],
    "TG1": [("MON", 4)],
    # Afternoon Theory Slots
    "A2": [("MON", 5), ("WED", 6)],
    "TA2": [("FRI", 7)],
    "B2": [("TUE", 5), ("THU", 6)],
    "TB2": [("MON", 7)],
    "C2": [("WED", 5), ("FRI", 6)],
    "TC2": [("TUE", 7)],
    "D2": [("THU", 5), ("MON", 6)],
    "TD2": [("WED", 7)],
    "E2": [("FRI", 5), ("TUE", 6)],
    "TE2": [("THU", 7)],
    "F2": [("MON", 8), ("WED", 8)],
    "TF2": [("FRI", 8)],
    "G2": [("TUE", 8), ("THU", 8)],
    "TG2": [("MON", 9)],
    # Morning Lab Slots (L1-L30)
    "L1": [("MON", 0)], "L2": [("MON", 1)], "L3": [("MON", 2)], "L4": [("MON", 3)], "L5": [("MON", 4)],
    "L7": [("TUE", 0)], "L8": [("TUE", 1)], "L9": [("TUE", 2)], "L10": [("TUE", 3)], "L11": [("TUE", 4)],
    "L13": [("WED", 0)], "L14": [("WED", 1)], "L15": [("WED", 2)], "L16": [("WED", 3)], "L17": [("WED", 4)],
    "L19": [("THU", 0)], "L20": [("THU", 1)], "L21": [("THU", 2)], "L22": [("THU", 3)], "L23": [("THU", 4)],
    "L25": [("FRI", 0)], "L26": [("FRI", 1)], "L27": [("FRI", 2)], "L28": [("FRI", 3)], "L29": [("FRI", 4)],
    # Afternoon Lab Slots (L31-L60)
    "L31": [("MON", 5)], "L32": [("MON", 6)], "L33": [("MON", 7)], "L34": [("MON", 8)], "L35": [("MON", 9)],
    "L37": [("TUE", 5)], "L38": [("TUE", 6)], "L39": [("TUE", 7)], "L40": [("TUE", 8)], "L41": [("TUE", 9)],
    "L43": [("WED", 5)], "L44": [("WED", 6)], "L45": [("WED", 7)], "L46": [("WED", 8)], "L47": [("WED", 9)],
    "L49": [("THU", 5)], "L50": [("THU", 6)], "L51": [("THU", 7)], "L52": [("THU", 8)], "L53": [("THU", 9)],
    "L55": [("FRI", 5)], "L56": [("FRI", 6)], "L57": [("FRI", 7)], "L58": [("FRI", 8)], "L59": [("FRI", 9)],
}

# VIT CAT Exam Day Groupings (Theory base slots scheduled on the same exam day)
CAT_EXAM_DAY: Dict[str, int] = {
    "A1": 1, "A2": 1,
    "B1": 2, "B2": 2,
    "C1": 3, "C2": 3,
    "D1": 4, "D2": 4,
    "E1": 5, "E2": 5,
    "F1": 6, "F2": 6,
    "G1": 7, "G2": 7,
}

# Campus walking distance scale (0 = same building, 1 = nearby, 2 = medium, 3 = far)
BUILDING_DISTANCE: Dict[Tuple[str, str], int] = {
    ("PRP", "SJT"): 1,
    ("PRP", "TT"): 3,
    ("PRP", "SMV"): 3,
    ("SJT", "TT"): 2,
    ("SJT", "SMV"): 3,
    ("TT", "SMV"): 1,
}


def get_building_distance(b1: str, b2: str) -> int:
    if b1 == b2:
        return 0
    return BUILDING_DISTANCE.get((b1, b2), BUILDING_DISTANCE.get((b2, b1), 2))


def get_offering_blocks(offering: CourseOffering) -> List[Tuple[str, int]]:
    blocks: List[Tuple[str, int]] = []
    for slot in offering.slots:
        blocks.extend(SLOT_TIME_BLOCKS.get(slot, []))
    return blocks


def count_double_cats(offerings: List[CourseOffering]) -> int:
    """Counts how many CAT exam days have 2 or more theory exams."""
    day_counts: Dict[int, int] = defaultdict(int)
    for offering in offerings:
        if offering.course_type == "LAB":
            continue
        exam_days: Set[int] = {
            CAT_EXAM_DAY[slot] for slot in offering.slots if slot in CAT_EXAM_DAY
        }
        for day in exam_days:
            day_counts[day] += 1
    return sum(1 for count in day_counts.values() if count >= 2)


# ---------------------------------------------------------------------------
# STAGE 1: Hard Constraint Rules (Open/Closed SOLID Interface)
# ---------------------------------------------------------------------------
class HardRule(ABC):
    @abstractmethod
    def is_valid(self, offerings: List[CourseOffering], constraints: HardConstraints) -> bool:
        pass


class ZeroClashRule(HardRule):
    """Guarantees zero overlapping time blocks across all theory and lab slots."""
    def is_valid(self, offerings: List[CourseOffering], constraints: HardConstraints) -> bool:
        occupied: Set[Tuple[str, int]] = set()
        for offering in offerings:
            for block in get_offering_blocks(offering):
                if block in occupied:
                    return False
                occupied.add(block)
        return True


class CreditBoundsRule(HardRule):
    """Enforces min_credits <= total_credits <= max_credits."""
    def is_valid(self, offerings: List[CourseOffering], constraints: HardConstraints) -> bool:
        total = sum(o.credits for o in offerings)
        return constraints.min_credits <= total <= constraints.max_credits


class BlockedSlotsRule(HardRule):
    """Rejects any schedule containing user-blocked slots."""
    def is_valid(self, offerings: List[CourseOffering], constraints: HardConstraints) -> bool:
        if not constraints.blocked_slots:
            return True
        blocked = set(constraints.blocked_slots)
        for offering in offerings:
            if any(slot in blocked for slot in offering.slots):
                return False
        return True


class Avoid8AMRule(HardRule):
    """Rejects schedules with any 8:00 AM class (period index 0) when enabled."""
    def is_valid(self, offerings: List[CourseOffering], constraints: HardConstraints) -> bool:
        if not constraints.avoid_8am:
            return True
        for offering in offerings:
            if any(period == 0 for _, period in get_offering_blocks(offering)):
                return False
        return True


class Cutoff5PMRule(HardRule):
    """Rejects schedules with any class at or after 5:00 PM (period >= 8) when enabled."""
    def is_valid(self, offerings: List[CourseOffering], constraints: HardConstraints) -> bool:
        if not constraints.cutoff_5pm:
            return True
        for offering in offerings:
            if any(period >= 8 for _, period in get_offering_blocks(offering)):
                return False
        return True


class DoubleCATRule(HardRule):
    """Rejects schedules with two or more CAT exams on the same day when enabled."""
    def is_valid(self, offerings: List[CourseOffering], constraints: HardConstraints) -> bool:
        if not constraints.prevent_double_cat:
            return True
        return count_double_cats(offerings) == 0


# ---------------------------------------------------------------------------
# STAGE 2: Weighted Scoring Rules (Returns normalized 0.0 - 100.0 score)
# ---------------------------------------------------------------------------
class ScoringRule(ABC):
    name: str

    @abstractmethod
    def score(self, offerings: List[CourseOffering]) -> float:
        pass


class FacultyTierScorer(ScoringRule):
    """Scores based on faculty tiers: Tier 1 = 100, Tier 2 = 65, Tier 3 = 30."""
    name = "faculty"
    TIER_POINTS = {1: 100.0, 2: 65.0, 3: 30.0}

    def score(self, offerings: List[CourseOffering]) -> float:
        if not offerings:
            return 0.0
        total = sum(self.TIER_POINTS[o.faculty_tier] for o in offerings)
        return round(total / len(offerings), 2)


class ScheduleComfortScorer(ScoringRule):
    """Rewards compact daily schedules with minimal awkward idle gaps."""
    name = "comfort"

    def score(self, offerings: List[CourseOffering]) -> float:
        day_periods: Dict[str, List[int]] = defaultdict(list)
        for offering in offerings:
            for day, period in get_offering_blocks(offering):
                day_periods[day].append(period)

        total_gaps = 0
        for periods in day_periods.values():
            sorted_p = sorted(set(periods))
            for i in range(len(sorted_p) - 1):
                gap = sorted_p[i + 1] - sorted_p[i] - 1
                # Ignore the standard lunch break between period 4 (12 PM) and 5 (2 PM)
                if sorted_p[i] <= 4 and sorted_p[i + 1] >= 5:
                    gap = max(0, gap - 1)
                total_gaps += gap

        return round(max(0.0, 100.0 - (total_gaps * 8.0)), 2)


class CommutePriorityScorer(ScoringRule):
    """Penalizes back-to-back classes located in distant campus buildings."""
    name = "commute"

    def score(self, offerings: List[CourseOffering]) -> float:
        day_schedule: Dict[str, List[Tuple[int, str]]] = defaultdict(list)
        for offering in offerings:
            for day, period in get_offering_blocks(offering):
                day_schedule[day].append((period, offering.venue))

        penalty = 0
        for entries in day_schedule.values():
            entries.sort(key=lambda x: x[0])
            for i in range(len(entries) - 1):
                p1, v1 = entries[i]
                p2, v2 = entries[i + 1]
                # Only penalize immediate back-to-back classes
                if p2 - p1 == 1:
                    penalty += get_building_distance(v1, v2)

        return round(max(0.0, 100.0 - (penalty * 10.0)), 2)