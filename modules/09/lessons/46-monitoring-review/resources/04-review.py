MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 46: Monitoring review
Resource: review.py
Purpose: Repeat the worked calculations from the three supplied CSV files using Python's standard library.

import csv


def read_windows(filename):
    with open(filename, newline="", encoding="utf-8") as source:
        return {row["window"]: row for row in csv.DictReader(source)}


def pct(part, whole):
    return 100 * int(part) / int(whole)


service = read_windows("service.csv")
inputs = read_windows("inputs.csv")
outcomes = read_windows("outcomes.csv")

for window in ("before", "after"):
    s = service[window]
    i = inputs[window]
    o = outcomes[window]
    print(
        f"{window} service: artifact={s['artifact']} "
        f"requests={s['requests']} "
        f"server_error_pct={pct(s['server_errors'], s['requests']):.1f} "
        f"p95_ms={s['p95_ms']} cpu_peak_pct={s['cpu_peak_pct']}"
    )
    print(
        f"{window} inputs: captured={i['captured_inputs']} "
        f"missing_income_pct={pct(i['missing_income'], i['captured_inputs']):.1f} "
        f"partner_channel_pct={pct(i['partner_channel'], i['captured_inputs']):.1f}"
    )
    print(
        f"{window} outcomes: eligible={o['eligible']} "
        f"matched={o['matched_labels']} "
        f"label_coverage_pct={pct(o['matched_labels'], o['eligible']):.1f} "
        f"matched_accuracy_pct={pct(o['correct'], o['matched_labels']):.1f}"
    )


Verified course plan date: 2026-11-04