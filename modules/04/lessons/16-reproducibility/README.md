# 16. Reproducibility

[Course index](../../../../README.md)

## Learning objective

Rebuild the supplied artifact from documented inputs and compare the result with the baseline.

## Materials

On Ubuntu, complete the [virtual-environment prerequisite](../../../../README.md#ubuntu-prerequisite-for-virtual-environments) before following the environment creation commands.

- [requirements.txt](resources/01-requirements.txt) — Pinned packages for the Python 3.11 demonstration environment.
- [config.json](resources/02-config.json) — Recorded model settings and comparison tolerance.
- [training.csv](resources/03-training.csv) — Fixed example data used to fit the pipeline.
- [validation.csv](resources/04-validation.csv) — Fixed ordered rows used to compare saved model behavior.
- [train.py](resources/05-train.py) — Rebuild the saved pipeline and write an inspectable record for each run.
- [compare.py](resources/06-compare.py) — Compare documented inputs, runtime, and validation behavior without treating artifact-byte equality as the only test.
- [Run commands](resources/07-Run-commands.txt) — Run the two builds and comparison from the directory containing the supplied files.
- [Technical references](resources/08-Technical-references.txt) — Documentation supporting the dependency, environment-record, randomness, and artifact-handling choices in this exercise.

## Check your understanding

A repeated build can be compared using recorded inputs and results.

## Next lesson

Next, decide what to protect, keep, and retire.

## Complete practice folder

Start with the [standalone setup and inputs](practice/README.md). It keeps the four raw inputs beside the two scripts so the documented relative paths work.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [compare.py](practice/compare.py)
- [train.py](practice/train.py)
