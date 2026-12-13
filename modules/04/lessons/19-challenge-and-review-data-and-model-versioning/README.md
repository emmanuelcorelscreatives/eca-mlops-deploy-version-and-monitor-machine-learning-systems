# 19. Challenge and review: Data and model versioning

[Course index](../../../../README.md)

## Learning objective

Detect an input or configuration change that prevents a meaningful baseline comparison.

## Materials

- [versioning_challenge.py](resources/01-versioning_challenge.py) — Creates a small recorded baseline, makes one controlled training-data change, attempts rebuild comparisons, retains the first failed comparison, and safely restores the example input.
- [Baseline comparison review](resources/02-Baseline-comparison-review.txt) — Provides a concise record for applying the same input-change challenge to a previously documented build.

## Runnable local practice

Follow [Changed-input challenge](../../../../LOCAL-LABS.md#changed-input-challenge) for setup, expected results, and checks.

## Check your understanding

A repeated build can be compared meaningfully with the baseline.

## Next lesson

Next, put the documented artifact behind a validated inference boundary.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [versioning_challenge.py](practice/versioning_challenge.py)
