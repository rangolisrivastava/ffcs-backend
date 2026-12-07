from fastapi.testclient import TestClient
from api import app, SAMPLE_OFFERINGS

client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "engine": "deterministic"}


def test_sample_data():
    res = client.get("/sample-data")
    assert res.status_code == 200
    assert len(res.json()) == len(SAMPLE_OFFERINGS)


def test_generate_is_deterministic_and_clash_free():
    payload = {
        "offerings": [o.model_dump() for o in SAMPLE_OFFERINGS],
        "subject_priority": ["BCSE202L", "BCSE303L", "BCSE103E"],
        "constraints": {
            "min_credits": 14.0,
            "max_credits": 27.0,
            "prevent_double_cat": True,
            "avoid_8am": False,
            "cutoff_5pm": False,
            "blocked_slots": [],
        },
        "goal_priority_order": ["faculty", "comfort", "commute"],
        "max_variants": 3,
    }
    res1 = client.post("/generate", json=payload)
    res2 = client.post("/generate", json=payload)

    assert res1.status_code == 200
    data1, data2 = res1.json(), res2.json()
    assert len(data1["variants"]) > 0

    # Deterministic check: identical scores & slots across runs
    assert data1["variants"][0]["total_score"] == data2["variants"][0]["total_score"]
    assert data1["variants"][0]["occupied_slots"] == data2["variants"][0]["occupied_slots"]

    # Zero double-CATs when prevent_double_cat is True
    assert data1["variants"][0]["double_cat_count"] == 0