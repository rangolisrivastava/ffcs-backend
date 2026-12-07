from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator


OptimizationGoal = Literal["faculty", "comfort", "commute"]


class CourseOffering(BaseModel):
    """Represents a single faculty/slot section of a VIT FFCS course."""
    course_code: str = Field(..., min_length=3, examples=["BCSE202L"])
    course_title: str = Field(..., min_length=2, examples=["Data Structures and Algorithms"])
    credits: float = Field(..., gt=0, le=10, examples=[3.0])
    faculty: str = Field(..., min_length=2, examples=["Dr. Ramesh Kumar"])
    faculty_tier: Literal[1, 2, 3] = Field(default=2, description="1=Preferred, 2=Acceptable, 3=Fallback")
    slots: List[str] = Field(..., min_length=1, examples=[["A1", "TA1"]])
    course_type: Literal["THEORY", "LAB", "EMBEDDED"] = "THEORY"
    venue: str = Field(default="PRP", examples=["PRP", "SJT", "TT", "SMV"])

    @field_validator("slots")
    @classmethod
    def normalize_slots(cls, v: List[str]) -> List[str]:
        cleaned = [slot.strip().upper() for slot in v if slot.strip()]
        if not cleaned:
            raise ValueError("At least one valid slot is required.")
        return cleaned

    @field_validator("course_code", "venue")
    @classmethod
    def normalize_upper(cls, v: str) -> str:
        return v.strip().upper()


class HardConstraints(BaseModel):
    """Stage 1 strict pass/fail filters."""
    min_credits: float = Field(default=16.0, ge=0.0)
    max_credits: float = Field(default=27.0, le=30.0)
    prevent_double_cat: bool = Field(default=True)
    avoid_8am: bool = Field(default=False)
    cutoff_5pm: bool = Field(default=False)
    blocked_slots: List[str] = Field(default_factory=list)

    @field_validator("blocked_slots")
    @classmethod
    def normalize_blocked(cls, v: List[str]) -> List[str]:
        return [slot.strip().upper() for slot in v if slot.strip()]


class GenerateRequest(BaseModel):
    """Input payload for the deterministic timetable engine."""
    offerings: List[CourseOffering] = Field(..., min_length=1)
    subject_priority: List[str] = Field(
        default_factory=list,
        description="Ordered list of course codes from highest to lowest priority.",
    )
    constraints: HardConstraints = Field(default_factory=HardConstraints)
    goal_priority_order: List[OptimizationGoal] = Field(
        default=["faculty", "comfort", "commute"],
        min_length=3,
        max_length=3,
    )
    max_variants: int = Field(default=3, ge=1, le=10)

    @field_validator("subject_priority")
    @classmethod
    def normalize_subjects(cls, v: List[str]) -> List[str]:
        return [code.strip().upper() for code in v if code.strip()]

    @field_validator("goal_priority_order")
    @classmethod
    def validate_unique_goals(cls, v: List[OptimizationGoal]) -> List[OptimizationGoal]:
        if len(set(v)) != 3:
            raise ValueError("goal_priority_order must contain each of 'faculty', 'comfort', and 'commute' exactly once.")
        return v


class TimetableVariant(BaseModel):
    """A single valid, deterministically scored timetable option."""
    rank: int
    total_score: float
    total_credits: float
    selected_offerings: List[CourseOffering]
    occupied_slots: List[str]
    score_breakdown: Dict[str, float]
    double_cat_count: int = 0


class GenerateResponse(BaseModel):
    """Output payload returned by the timetable engine."""
    variants: List[TimetableVariant]
    total_combinations_evaluated: int
    latency_ms: float
    message: str