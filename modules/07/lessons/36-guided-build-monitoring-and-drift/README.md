# 36. Guided build: Monitoring and drift

[Course index](../../../../README.md)

## Learning objective

Produce a monitoring report that separates data quality, drift, and label-supported performance.

## Materials

- [monitor.py](resources/01-monitor.py) — Runnable, standard-library example that retains sample inputs and produces separate monitoring reports for normal and shifted traffic.
- [Monitoring report review checklist](resources/02-Monitoring-report-review-checklist.txt) — Quick check that a completed report preserves the evidence and keeps its conclusions within the observed populations.

## Runnable local practice

Follow [Normal versus shifted windows](../../../../LOCAL-LABS.md#normal-versus-shifted-windows) for setup, expected results, and checks.

## Check your understanding

Your monitoring report distinguishes different kinds of evidence.

## Next lesson

Next, investigate a shifted sample that invites an unsupported conclusion.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [monitor.py](practice/monitor.py)
