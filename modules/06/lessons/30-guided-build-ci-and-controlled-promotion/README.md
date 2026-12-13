# 30. Guided build: CI and controlled promotion

[Course index](../../../../README.md)

## Learning objective

Build and verify a candidate-to-staging promotion workflow with enforced gates and an approval record.

## Offline practice

Use the [offline companion](practice/README.md) for the bounded exercise. The original handouts below are retained for reference; no hosted workflow or staging action is required or verified.

## Materials

- [stage-candidate.yml](resources/01-stage-candidate.yml) — A candidate-to-staging workflow to adapt to the repository’s existing contract, tests, artifacts, and agreed release criteria.
- [gate.py](resources/02-gate.py) — A concrete comparison gate that stops on a missing file, schema mismatch, hash mismatch, missing slice, or failed agreed metric rule.
- [promote.py](resources/03-promote.py) — A staging identity check and decision-record writer that uses the workflow run’s actual environment review.
- [Run review](resources/04-Run-review.txt) — A compact way to inspect the actual outcome without substituting an approval for a successful staging job.
- [Interface references](resources/05-Interface-references.txt) — Source grounding for the GitHub controls and artifact behavior used by the example.

## Check your understanding

Your staging workflow connects an artifact to its checks and decision.

## Next lesson

Next, try to push a failing candidate past the gate.

- [Extracted promote.py](practice/promote.py) — source-only copy; read the original resource for setup and checks.

- [Extracted gate.py](practice/gate.py) — source-only copy; read the original resource for setup and checks.
