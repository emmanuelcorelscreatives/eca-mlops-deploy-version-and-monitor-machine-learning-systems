# Paired ETA evaluation gate (lesson 27)

Copy this folder into a fresh writable workspace. Python 3.10+ standard library
only. Run each command separately; the last three intentionally fail:

```text
python make_demo_data.py
python eval_gate.py gate_policy.json baseline.json candidate-pass.json
python eval_gate.py gate_policy.json baseline.json candidate-fail.json
python eval_gate.py gate_policy.json baseline.json candidate-missing.json
python eval_gate.py gate_policy.json baseline.json candidate-incompatible.json
```

| Candidate | Exit | Expected observation |
| --- | --- | --- |
| pass | 0 | Overall MAE 1.4500 min vs 1.5000 baseline; both slices pass. |
| fail | 1 | Overall MAE 1.1000 passes, but rural 2.2000 exceeds 2.0500. |
| missing | 2 | Rural has 19 cases, below the minimum of 20. No metric verdict. |
| incompatible | 2 | A case's actual value differs. No metric verdict. |

Challenge: explain why overall improvement cannot override the failed slice.
Then duplicate a case in a COPY of the passing candidate: expect exit 2 for
a duplicate ID. Preserve the original policy and rejected input/output.

Solution: IDs, actuals and slice membership must match; lower MAE is better
and every declared slice must pass. These are supplied synthetic predictions,
not training or registry evidence. An eval-set name is not cryptographic
provenance. Real release gates need controlled data identity and access.
