MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 36: Guided build: Monitoring and drift
Resource: monitor.py
Purpose: Runnable, standard-library example that retains sample inputs and produces separate monitoring reports for normal and shifted traffic.

import csv
import math
import sys
from pathlib import Path

WINDOWS = {
    "reference": "2026-10-01 10:00–10:08 UTC",
    "normal": "2026-10-02 10:00–10:08 UTC",
    "shifted": "2026-10-03 10:00–10:08 UTC",
}
AS_OF = "2026-10-04 12:00 UTC"
MODEL = "model-v1"
ROUTE = "/predict"
FIELDS = ["request_id", "age_days", "predicted", "label",
          "latency_ms", "status", "cpu_pct"]
REFERENCE = [10, 12, 14, 16, 18, 20, 22, 24]
SAMPLES = {
    "normal": [
        ("n1", "11", "0", "0", "30", "200", "42"),
        ("n2", "13", "0", "0", "32", "200", "44"),
        ("n3", "15", "1", "1", "34", "200", "46"),
        ("n4", "17", "0", "0", "35", "200", "48"),
        ("n5", "19", "1", "",  "37", "200", "45"),
        ("n6", "21", "0", "0", "39", "200", "47"),
        ("n7", "23", "1", "1", "41", "200", "49"),
        ("n8", "25", "1", "",  "42", "200", "51"),
    ],
    "shifted": [
        ("s1", "21", "1", "1", "31", "200", "43"),
        ("s2", "23", "1", "0", "33", "200", "45"),
        ("s3", "25", "1", "1", "35", "200", "47"),
        ("s4", "27", "0", "",  "37", "200", "49"),
        ("s5", "29", "1", "",  "39", "200", "51"),
        ("s6", "31", "1", "",  "41", "200", "53"),
        ("s7", "33", "0", "",  "43", "200", "55"),
        ("s8", "",   "",  "",  "45", "400", "57"),
    ],
}


def create_input_if_absent(path, fieldnames, rows):
    if path.exists():
        return
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def pct(part, whole):
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("normal", "shifted"):
        raise SystemExit("Usage: python3 monitor.py normal|shifted")
    window = sys.argv[1]
    create_input_if_absent(
        Path("reference.csv"), ["age_days"],
        [{"age_days": value} for value in REFERENCE],
    )
    for name, sample in SAMPLES.items():
        create_input_if_absent(
            Path(f"{name}.csv"), FIELDS,
            [dict(zip(FIELDS, values)) for values in sample],
        )

    reference = read_rows(Path("reference.csv"))
    rows = read_rows(Path(f"{window}.csv"))
    if not rows or not reference:
        raise SystemExit("Both reference and window inputs need rows.")
    accepted = [row for row in rows if row["status"] == "200"
                and row["age_days"] != ""]
    if not accepted:
        raise SystemExit("The window needs an accepted row with age_days.")
    labeled = [row for row in accepted
               if row["label"] in ("0", "1")
               and row["predicted"] in ("0", "1")]
    missing = [row for row in rows if row["age_days"] == ""]
    four_xx = sum(400 <= int(row["status"]) < 500 for row in rows)
    five_xx = sum(500 <= int(row["status"]) < 600 for row in rows)
    latencies = sorted(int(row["latency_ms"]) for row in rows)
    p95 = latencies[math.ceil(0.95 * len(latencies)) - 1]
    peak_cpu = max(int(row["cpu_pct"]) for row in rows)
    reference_high = sum(int(row["age_days"]) >= 20 for row in reference)
    observed_high = sum(int(row["age_days"]) >= 20 for row in accepted)
    difference_pp = 100 * (observed_high / len(accepted)
                           - reference_high / len(reference))
    correct = sum(row["predicted"] == row["label"] for row in labeled)
    service_review = five_xx > 0 or p95 > 100 or peak_cpu >= 90
    quality_review = bool(missing)
    distribution_review = abs(difference_pp) >= 25
    coverage_review = len(labeled) / len(accepted) < 0.50
    state = lambda review: "REVIEW" if review else "CLEAR"
    missing_ids = ", ".join(row["request_id"] for row in missing) or "none"

    report = f"""MONITORING REPORT | {ROUTE} | {MODEL}
Observed window: {window} | {WINDOWS[window]}
Reference window: {WINDOWS['reference']} | reference.csv (previous accepted traffic)
As of: {AS_OF}
Inputs: reference.csv; {window}.csv | generated example traffic, retained on disk
Review rules (example): 5xx > 0; p95 > 100 ms; sampled CPU >= 90%;
  missing age_days > 0; absolute share difference >= 25.0 percentage points;
  label coverage < 50.0% prompts a coverage review.

SERVICE INDICATORS
Requests: {len(rows)} | HTTP 4xx: {four_xx}/{len(rows)} | HTTP 5xx: {five_xx}/{len(rows)}
Observed latency p95: {p95} ms (nearest rank, all recorded requests)
Maximum sampled CPU: {peak_cpu}% (request-time samples)
Service threshold status: {state(service_review)}
Owner: serving on-call; inspect status codes, timing, and resource samples.

DATA QUALITY
Missing required age_days: {len(missing)}/{len(rows)} ({pct(len(missing), len(rows))})
Request IDs missing age_days: {missing_ids}
Quality threshold status: {state(quality_review)}
Owner: serving on-call and upstream feed owner; inspect rejected payload and source mapping.

INPUT DISTRIBUTION
Population: accepted requests with age_days present.
Reference age_days >= 20: {reference_high}/{len(reference)} ({pct(reference_high, len(reference))})
Observed age_days >= 20: {observed_high}/{len(accepted)} ({pct(observed_high, len(accepted))})
Share difference: {difference_pp:+.1f} percentage points
Distribution threshold status: {state(distribution_review)}
Owner: data owner; check upstream batches and traffic mix.
This is a feature-share comparison, not a measure of prediction quality.

AVAILABLE OUTCOMES
Population: accepted requests with age_days present.
Label coverage: {len(labeled)}/{len(accepted)} ({pct(len(labeled), len(accepted))})
Correct among labeled requests: {correct}/{len(labeled)} ({pct(correct, len(labeled))})
Coverage threshold status: {state(coverage_review)}
Owner: evaluation owner; check outcome join, delay, and labeled-request mix.
Correctness applies only to currently labeled requests, as of the time above.

FIRST INVESTIGATION OWNERS
Service: serving on-call | Quality: serving on-call and upstream feed owner
Distribution: data owner | Coverage and outcomes: evaluation owner
Limits: eight example requests per window; one feature-share check; CPU sampled
at recorded requests; rejected requests excluded from input and outcome comparisons;
unavailable or selectively arriving labels limit performance conclusions.
"""
    output = Path(f"{window}_report.txt")
    output.write_text(report, encoding="utf-8")
    print(report)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()


Verified course plan date: 2026-11-04