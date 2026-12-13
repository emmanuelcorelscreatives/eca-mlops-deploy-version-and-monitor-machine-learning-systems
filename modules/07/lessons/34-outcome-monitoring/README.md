# 34. Outcome monitoring

[Course index](../../../../README.md)

## Learning objective

Measure realized model performance from available delayed labels and state its coverage limits.

## Materials

- [predictions.csv](resources/01-predictions.csv) — Synthetic served-prediction records for the outcome-monitoring exercise.
- [outcomes.csv](resources/02-outcomes.csv) — Synthetic delayed outcomes, including one label unavailable at the first reporting cutoff.
- [outcome_monitor.py](resources/03-outcome_monitor.py) — Run a reproducible as-of performance report with join checks, outcome-window eligibility, label coverage, and observed accuracy.
- [Run the two as-of reports](resources/04-Run-the-two-as-of-reports.txt) — Reproduce the lesson’s two cutoff-specific reports from the folder containing the three files.

## Standalone offline lab

The [practice guide](practice/README.md) includes commands, expected results and a review exercise. Copy just `practice/` to a writable folder; it does not need the rest of the repo or installed packages.

## Check your understanding

Measured performance is grounded in labeled outcomes and their limitations.

## Next lesson

Next, make monitoring alerts actionable for an owner.

## Python source files

Use these runnable copies with the fixtures and commands in the practice guide. The original handouts above are retained for reference.

- [outcome_monitor.py](practice/outcome_monitor.py)
