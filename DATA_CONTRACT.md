# Backend API Data Contract

All endpoints accept and return strictly JSON-serializable payloads. Synthetic mock data is shown below; no credentials, tokens, or personal student data are accepted or stored.

## 1. `POST /api/generate-timetables`

### Request Body
```json
{
  "preferences": {
    "allow_double_cat_day": false,
    "avoid_8am_classes": true,
    "end_by_5pm": true,
    "avoid_long_walks": true,
    "slot_preference": "morning",
    "primary_priority": "faculty"
  },
  "subject_priority": ["BCSE202L", "BCSE203E", "BMAT201L"],
  "excluded_faculty": ["Dr. Sample Excluded"],
  "offerings": [
    {
      "course_code": "BCSE202L",
      "course_name": "Data Structures and Algorithms",
      "faculty": "Dr. A. Sample",
      "faculty_tier": "preferred",
      "slot": "F1",
      "building": "PRP"
    },
    {
      "course_code": "BCSE202L",
      "course_name": "Data Structures and Algorithms",
      "faculty": "Prof. B. Backup",
      "faculty_tier": "backup",
      "slot": "A1",
      "building": "SJT"
    }
  ]
}
```

### Response Body
```json
{
  "status": "success",
  "master_timetable": {
    "variant": "Master (faculty)",
    "score": 140.0,
    "courses": [],
    "commute_warnings": [],
    "dropped_subjects": []
  },
  "variants": [
    {
      "variant": "Faculty-First",
      "score": 140.0,
      "courses": [],
      "commute_warnings": [],
      "dropped_subjects": []
    },
    {
      "variant": "Commute-First",
      "score": 130.0,
      "courses": [],
      "commute_warnings": [],
      "dropped_subjects": []
    },
    {
      "variant": "Comfort-First",
      "score": 125.0,
      "courses": [],
      "commute_warnings": [],
      "dropped_subjects": []
    }
  ]
}
```

## 2. `GET /api/walk-time?from_block=PRP&to_block=MB`

### Response Body
```json
{
  "from_block": "PRP",
  "to_block": "MB",
  "estimated_minutes": 14,
  "risk_level": "High-Risk Sprint"
}
```

## 3. `GET /api/health`

### Response Body
```json
{
  "status": "ok"
}
```