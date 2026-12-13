# 43. Challenge and review: Rollback and incident response

[Course index](../../../../README.md)

## Learning objective

Find and correct a rollback that fails health, compatibility, or prediction checks.

## Materials

- [rollback_lab.py](resources/01-rollback_lab.py) — Self-contained local recovery fixture that preserves failed checks, repairs one configuration mismatch, repeats the checks, and compares the evidence.
- [Recovery review worksheet](resources/02-Recovery-review-worksheet.txt) — Record an independent bad-rollout simulation and decide whether the rollback genuinely passed.

## Runnable local practice

Follow [Configuration-only recovery challenge](../../../../LOCAL-LABS.md#configuration-only-recovery-challenge) for setup, expected results, and checks.

## Check your understanding

The restored version passes health, compatibility, and prediction checks.

## Next lesson

Next, assess the supplied update for the final controlled release.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [rollback_lab.py](practice/rollback_lab.py)
