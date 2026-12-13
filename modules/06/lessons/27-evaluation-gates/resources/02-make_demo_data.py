MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 27: Evaluation gates
Resource: make_demo_data.py
Purpose: Generate reproducible paired example results, including a passing candidate, a failing candidate, and two incompatible inputs.

import json
from pathlib import Path

EVAL_SET = "eta-holdout-2026-10"


def make(urban_prediction, rural_prediction):
    rows = []
    for slice_name, prediction in (
        ("urban", urban_prediction),
        ("rural", rural_prediction),
    ):
        for number in range(1, 21):
            rows.append({
                "id": f"{slice_name}-{number:02d}",
                "slice": slice_name,
                "actual": 10.0,
                "prediction": prediction,
            })
    return {"eval_set": EVAL_SET, "rows": rows}


def save(filename, document):
    Path(filename).write_text(
        json.dumps(document, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


save("baseline.json", make(11.0, 12.0))
save("candidate-pass.json", make(11.0, 11.9))
save("candidate-fail.json", make(10.0, 12.2))

missing = make(11.0, 11.9)
missing["rows"].pop()
save("candidate-missing.json", missing)

incompatible = make(11.0, 11.9)
incompatible["rows"][0]["actual"] = 11.0
save("candidate-incompatible.json", incompatible)


Verified course plan date: 2026-11-04