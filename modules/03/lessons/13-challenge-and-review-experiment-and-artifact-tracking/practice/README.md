# Review a candidate and retain its original evidence

Copy this whole `practice/` folder to a new writable directory. Use Python 3
standard library; no environment creation, installation or MLflow server is
needed for this file-based review. From the copy, run each command separately:

```text
python3 -c "import shutil; shutil.copyfile('candidate_review.json', 'candidate_review_before.json')"
python3 review.py candidate_review_before.json > review_before.txt
```

The second command intentionally exits **1**. Read `review_before.txt`:
`RESULT: BLOCKED (3 issues)`. The issues are the training dataset digest
(`digest-a` vs `digest-b`), missing candidate code commit, and copied validation
score (`0.82` vs `0.79`). Version/run/artifact links should pass.

In a text editor change only these three fields in **candidate_review.json**:

- `version.tags.training_dataset_digest`: `digest-b`
- `version.tags.code_commit`: `a4d8c2f`
- `version.tags.validation_f1`: the string `"0.79"`, not a JSON number

Do not change the `run`, `artifact`, candidate identity or preserved before
file. The run metric and evaluation value stay numeric `0.79`. Then run:

```text
python3 review.py candidate_review.json > review_after.txt
```

Expected exit **0**, eleven `CHECK` lines and `RESULT: CONSISTENT`. Keep both
JSON files and both outputs. Explain each correction by citing the unchanged
linked-run field; compare with the supplied `resources/04-review_notes.txt` correction rationale
when working from the full repository. For a standalone copy, the three
corrections above are the same worked answer. Do not revise a run to make a
candidate tag appear correct. Consistency is not approval or proof of a
reproduced training job. `inspect_mlflow.py` is a separate existing-candidate
exercise with its own MLflow prerequisites, not a step in this file review.
