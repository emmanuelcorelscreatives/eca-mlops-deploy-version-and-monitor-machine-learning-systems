MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 37: Challenge and review: Monitoring and drift
Resource: review_check.py
Purpose: Check the practice counts from the supplied files without installing a monitoring package.

Save the following as review_check.py in monitor-review. In a terminal opened in that folder, run `py -3 review_check.py` on Windows, or `python3 review_check.py` on macOS or Linux.

```python
import csv


def read_rows(filename):
    with open(filename, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def usable(row):
    try:
        age = int(row["age"])
    except (TypeError, ValueError):
        return False
    return 18 <= age <= 90 and row["prediction"] in ("0", "1")


def percent(numerator, denominator):
    return 100 * numerator / denominator


reference = read_rows("reference.csv")
traffic = read_rows("traffic.csv")
labels = read_rows("labels.csv")
valid = [row for row in traffic if usable(row)]
reference_high = sum(int(row["age"]) >= 45 for row in reference)
traffic_high = sum(int(row["age"]) >= 45 for row in valid)
valid_by_id = {row["request_id"]: row for row in valid}
matched = [
    (valid_by_id[label["request_id"]], label)
    for label in labels
    if label["request_id"] in valid_by_id
]
correct = sum(prediction["prediction"] == label["actual"]
              for prediction, label in matched)

print(f"Logged requests: {len(traffic)}")
print(f"Usable predictions: {len(valid)}")
print(f"Invalid requests: {len(traffic) - len(valid)}")
print(f"Reference age >= 45: {reference_high}/{len(reference)} "
      f"({percent(reference_high, len(reference)):.1f}%)")
print(f"Usable traffic age >= 45: {traffic_high}/{len(valid)} "
      f"({percent(traffic_high, len(valid)):.1f}%)")
print(f"Matched labels: {len(matched)}/{len(valid)} usable predictions "
      f"({percent(len(matched), len(valid)):.1f}%)")
print(f"Correct among matched labels: {correct}/{len(matched)} "
      f"({percent(correct, len(matched)):.1f}%)")
```

Verified course plan date: 2026-11-04