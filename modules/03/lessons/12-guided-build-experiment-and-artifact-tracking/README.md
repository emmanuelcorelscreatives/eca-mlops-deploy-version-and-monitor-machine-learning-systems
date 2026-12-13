# 12. Guided build: Experiment and artifact tracking

[Course index](../../../../README.md)

## Learning objective

Register a candidate artifact with traceable training data, code, evaluation results, and package details.

## Materials

On Ubuntu, complete the [virtual-environment prerequisite](../../../../README.md#ubuntu-prerequisite-for-virtual-environments) before following the environment creation commands.

- [Local demonstration commands](resources/01-Local-demonstration-commands.txt) — Prepare the pinned example environment, execute the candidate build, and inspect the same MLflow database.
- [training.csv](resources/02-training.csv) — Small synthetic training input for the self-contained tracking demonstration.
- [evaluation.csv](resources/03-evaluation.csv) — Separate synthetic rows on which the demonstration records its measured evaluation result.
- [build_candidate.py](resources/04-build_candidate.py) — Complete local example that logs input and code provenance, packages a pipeline, registers a candidate, and checks its recorded references.

## Check your understanding

Your registered candidate points back to the evidence that produced it.

## Next lesson

Next, probe whether that provenance survives a deliberate mismatch.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [build_candidate.py](practice/build_candidate.py)
