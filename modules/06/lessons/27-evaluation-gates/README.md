# 27. Evaluation gates

[Course index](../../../../README.md)

## Learning objective

Define and test candidate-versus-baseline gates using agreed metrics and slices.

## Materials

- [gate_policy.json](resources/01-gate_policy.json) — Agreed example metric, evaluation reference, slices, minimum coverage, and regression limits.
- [make_demo_data.py](resources/02-make_demo_data.py) — Generate reproducible paired example results, including a passing candidate, a failing candidate, and two incompatible inputs.
- [eval_gate.py](resources/03-eval_gate.py) — Validate paired evaluation inputs, calculate overall and slice errors, and return a pipeline-usable gate status.

## Standalone offline lab

The [practice guide](practice/README.md) includes commands, expected results and a review exercise. Copy just `practice/` to a writable folder; it does not need the rest of the repo or installed packages.

## Check your understanding

Candidate quality has a defined, testable comparison with the baseline.

## Next lesson

Next, carry an approved artifact into staging without silently changing it.

## Python source files

Use these runnable copies with the fixtures and commands in the practice guide. The original handouts above are retained for reference.

- [eval_gate.py](practice/eval_gate.py)
- [make_demo_data.py](practice/make_demo_data.py)
