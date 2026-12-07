from typing import List
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from engine import TimetableEngine
from models import CourseOffering, GenerateRequest, GenerateResponse

app = FastAPI(
    title="VIT FFCS Master Timetable Engine",
    description="Deterministic 3-stage rule-based timetable generator (SOLID architecture).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = TimetableEngine()

# Realistic VIT CSE Sample Dataset (multiple sections, tiers, slots & venues)
SAMPLE_OFFERINGS: List[CourseOffering] = [
    # 1. Data Structures & Algorithms (Theory - 3 Credits)
    CourseOffering(
        course_code="BCSE202L",
        course_title="Data Structures and Algorithms",
        credits=3.0,
        faculty="Dr. Ramesh Kumar",
        faculty_tier=1,
        slots=["A1", "TA1"],
        course_type="THEORY",
        venue="PRP",
    ),
    CourseOffering(
        course_code="BCSE202L",
        course_title="Data Structures and Algorithms",
        credits=3.0,
        faculty="Prof. Ananya Sharma",
        faculty_tier=2,
        slots=["C1", "TC1"],
        course_type="THEORY",
        venue="SJT",
    ),
    CourseOffering(
        course_code="BCSE202L",
        course_title="Data Structures and Algorithms",
        credits=3.0,
        faculty="Dr. Vikram Rao",
        faculty_tier=1,
        slots=["A2", "TA2"],
        course_type="THEORY",
        venue="PRP",
    ),
    # 2. Data Structures & Algorithms Lab (Lab - 1 Credit)
    CourseOffering(
        course_code="BCSE202P",
        course_title="DSA Lab",
        credits=1.0,
        faculty="Dr. Ramesh Kumar",
        faculty_tier=1,
        slots=["L31", "L32"],
        course_type="LAB",
        venue="PRP",
    ),
    CourseOffering(
        course_code="BCSE202P",
        course_title="DSA Lab",
        credits=1.0,
        faculty="Prof. Ananya Sharma",
        faculty_tier=2,
        slots=["L37", "L38"],
        course_type="LAB",
        venue="SJT",
    ),
    # 3. Operating Systems (Theory - 3 Credits)
    CourseOffering(
        course_code="BCSE303L",
        course_title="Operating Systems",
        credits=3.0,
        faculty="Dr. Meera Nair",
        faculty_tier=1,
        slots=["B1", "TB1"],
        course_type="THEORY",
        venue="PRP",
    ),
    CourseOffering(
        course_code="BCSE303L",
        course_title="Operating Systems",
        credits=3.0,
        faculty="Dr. Suresh Menon",
        faculty_tier=2,
        slots=["D1", "TD1"],
        course_type="THEORY",
        venue="SJT",
    ),
    CourseOffering(
        course_code="BCSE303L",
        course_title="Operating Systems",
        credits=3.0,
        faculty="Prof. Karthik V",
        faculty_tier=3,
        slots=["B2", "TB2"],
        course_type="THEORY",
        venue="TT",
    ),
    # 4. Object-Oriented Programming (Embedded - 4 Credits)
    CourseOffering(
        course_code="BCSE103E",
        course_title="Object-Oriented Programming",
        credits=4.0,
        faculty="Dr. Priya Sundaram",
        faculty_tier=1,
        slots=["F1", "TF1", "L43", "L44"],
        course_type="EMBEDDED",
        venue="SJT",
    ),
    CourseOffering(
        course_code="BCSE103E",
        course_title="Object-Oriented Programming",
        credits=4.0,
        faculty="Prof. Arjun Das",
        faculty_tier=2,
        slots=["G1", "TG1", "L49", "L50"],
        course_type="EMBEDDED",
        venue="PRP",
    ),
    # 5. Multivariable Calculus (Theory - 4 Credits)
    CourseOffering(
        course_code="BMAT102L",
        course_title="Differential Equations & Transforms",
        credits=4.0,
        faculty="Dr. Lakshmi Narayanan",
        faculty_tier=1,
        slots=["D1", "TD1"],
        course_type="THEORY",
        venue="TT",
    ),
    CourseOffering(
        course_code="BMAT102L",
        course_title="Differential Equations & Transforms",
        credits=4.0,
        faculty="Dr. Arvind Patel",
        faculty_tier=2,
        slots=["C2", "TC2"],
        course_type="THEORY",
        venue="SMV",
    ),
    # 6. Engineering Physics (Theory - 3 Credits)
    CourseOffering(
        course_code="BPHY101L",
        course_title="Engineering Physics",
        credits=3.0,
        faculty="Dr. Kavitha R",
        faculty_tier=1,
        slots=["E1", "TE1"],
        course_type="THEORY",
        venue="TT",
    ),
    CourseOffering(
        course_code="BPHY101L",
        course_title="Engineering Physics",
        credits=3.0,
        faculty="Dr. Rajeshwari S",
        faculty_tier=2,
        slots=["G1", "TG1"],
        course_type="THEORY",
        venue="SMV",
    ),
    CourseOffering(
        course_code="BPHY101L",
        course_title="Engineering Physics",
        credits=3.0,
        faculty="Prof. Deepak Joshi",
        faculty_tier=3,
        slots=["F2", "TF2"],
        course_type="THEORY",
        venue="TT",
    ),
]


@app.get("/health")
def health_check():
    return {"status": "ok", "engine": "deterministic"}


@app.get("/sample-data", response_model=List[CourseOffering])
def get_sample_data():
    """Returns a built-in VIT CSE course catalog for instant testing."""
    return SAMPLE_OFFERINGS


@app.post("/generate", response_model=GenerateResponse)
def generate_timetables(request: GenerateRequest):
    """Runs the 3-stage deterministic rule engine and returns top ranked variants."""
    return engine.generate(request)