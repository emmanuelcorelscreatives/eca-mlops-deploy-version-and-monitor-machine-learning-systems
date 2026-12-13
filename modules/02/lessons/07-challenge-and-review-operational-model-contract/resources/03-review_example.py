MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 7: Challenge and review: Operational model contract
Resource: review_example.py
Purpose: Runnable, standard-library-only practice probe for one valid and three changed requests.

import json


def baseline_predict(row):
    """Small practice calculation; replace with your own baseline call for your review."""
    estimate = max(0, round(20 + 2 * row["temperature_c"] - 3 * row["rain_mm"]))
    return {"estimated_checkouts": estimate}


cases = [
    ("valid", '{"temperature_c":18,"rain_mm":2}'),
    ("text_temperature", '{"temperature_c":"18","rain_mm":2}'),
    ("boolean_temperature", '{"temperature_c":true,"rain_mm":2}'),
    ("missing_rain", '{"temperature_c":18}'),
]


for name, request_text in cases:
    print(f"case: {name}")
    print(f"input: {request_text}")
    try:
        response = baseline_predict(json.loads(request_text))
        print(f"observed: {json.dumps(response, sort_keys=True)}")
    except Exception as exc:
        print(f"observed: {type(exc).__name__}: {exc}")
    print()

# From the directory containing this file, run: python3 review_example.py
# On a Windows setup using the Python launcher, run: py review_example.py


Verified course plan date: 2026-11-04