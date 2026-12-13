MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 33: Input drift
Resource: input_drift_demo.py
Purpose: Runnable, dependency-free synthetic input-distribution comparison used in the demonstration.

import sys

REFERENCE = {
    "id": "synthetic-reference-v1",
    "period": "2026-10-01 to 2026-10-07",
    "age_years": [20, 25, 30, 35, 40] * 4,
    "channel": ["web"] * 12 + ["mobile"] * 8,
}

NORMAL = {
    "period": "2026-10-08 to 2026-10-14",
    "age_years": [40, 35, 30, 25, 20] * 4,
    "channel": ["web"] * 11 + ["mobile"] * 9,
}

SHIFTED = {
    "period": "2026-10-15 to 2026-10-21",
    "age_years": [age + 20 for age in REFERENCE["age_years"]],
    "channel": ["web"] * 4 + ["mobile"] * 16,
}

WINDOWS = {"normal": NORMAL, "shifted": SHIFTED}

AGE_BANDS = (
    ("under 30", lambda age: age < 30),
    ("30 to 44", lambda age: 30 <= age < 45),
    ("45 plus", lambda age: age >= 45),
)


def show_distribution(feature, groups, reference_size, window_size):
    print(f"Feature: {feature}")
    for label, reference_count, window_count in groups:
        reference_percent = 100 * reference_count / reference_size
        window_percent = 100 * window_count / window_size
        difference = window_percent - reference_percent
        print(
            f"  {label}: {reference_percent:.0f}% -> "
            f"{window_percent:.0f}% ({difference:+.0f} pp)"
        )


def report(name):
    window = WINDOWS[name]
    reference_size = len(REFERENCE["age_years"])
    window_size = len(window["age_years"])
    assert reference_size == len(REFERENCE["channel"]) == 20
    assert window_size == len(window["channel"]) == 20

    print(
        f"Reference: {REFERENCE['id']} | {REFERENCE['period']} | "
        f"{reference_size} records"
    )
    print(f"Window: {name} | {window['period']} | {window_size} records")
    print("Coverage: all generated records; synthetic traffic")

    age_groups = [
        (
            label,
            sum(test(age) for age in REFERENCE["age_years"]),
            sum(test(age) for age in window["age_years"]),
        )
        for label, test in AGE_BANDS
    ]
    show_distribution("age_years", age_groups, reference_size, window_size)

    channel_groups = [
        (
            channel,
            REFERENCE["channel"].count(channel),
            window["channel"].count(channel),
        )
        for channel in ("web", "mobile")
    ]
    show_distribution("channel", channel_groups, reference_size, window_size)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in WINDOWS:
        raise SystemExit("Usage: python3 input_drift_demo.py normal|shifted")
    report(sys.argv[1])


Verified course plan date: 2026-11-04