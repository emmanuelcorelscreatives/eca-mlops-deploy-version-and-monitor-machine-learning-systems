# 13. Challenge and review: Experiment and artifact tracking

[Course index](../../../../README.md)

## Learning objective

Detect and correct a candidate whose artifact provenance is incomplete or inconsistent.

## Runnable file review

The [practice guide](practice/README.md) supplies the exact candidate input beside the extracted checker, commands, expected blocked result and correction steps.

## Materials

- [candidate_review.json](resources/01-candidate_review.json) — A deliberately inconsistent, self-contained candidate record for the review demonstration.
- [review.py](resources/02-review.py) — Read-only comparison of the example candidate, artifact, run inputs, code reference, and evaluation record.
- [inspect_mlflow.py](resources/03-inspect_mlflow.py) — Read a student's existing MLflow model version and linked run without changing either record.
- [review_notes.txt](resources/04-review_notes.txt) — Example correction rationale and a reusable evidence checklist for the student's candidate.

## Check your understanding

Each candidate artifact maps to its training data, code, and evaluation results.

## Next lesson

Next, make the underlying data reference stable and verifiable.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [inspect_mlflow.py](practice/inspect_mlflow.py)
- [review.py](practice/review.py)
