# L30 — Compare candidate evidence and verify a checked copy

Use Python 3.10+ standard library. Copy this folder to a writable workspace.
Run only the offline scripts named here, from that copy. A workspace argument
must be a new directory for `make_inputs.py`. Nothing loads a model, connects
to a service, creates a review, or performs promotion. The original `gate.py`
and `promote.py` and workflow handout are historical hosted demonstration
sources to read, **not** offline commands. Do not install, dispatch, or fill in
hosted run/review data for this exercise.

```text
python make_inputs.py pass pass-case
python offline_review.py check pass-case
python offline_review.py review pass-case
python make_inputs.py slice-fail fail-case
python offline_review.py check fail-case
```

The generator supplies candidate/baseline manifests, separate evaluation
reports, an ordered input schema and contract, a stdlib-only lock marker, and
inert `model.bytes` (a stand-in for the handout's `model.joblib`, not an ML
artifact). `context.json` carries an offline case/revision and declared common
evaluation-set label, not a Git commit or workflow-run identifier. The generator
makes the local `candidate-checked` evidence copy only for a technical pass.
There is no `staging-package` or decision output. Review compares its whole
member set and hashes with expected local inputs and recomputes gate evidence;
a copied name or `passed` flag alone does not establish identity.

| Step | Expected result |
| --- | --- |
| `check pass-case` | Exit 0; overall 0.82 ≥ 0.81, rural 0.79 exactly at the 0.79 floor, urban 0.85 ≥ 0.79. **Promotion HELD.** |
| `review pass-case` | Exit 0; local evidence copy matches context, inputs and comparison. Authorization not evaluated offline. **Promotion HELD.** |
| `check fail-case` | Exit 1; overall 0.81 meets baseline, rural 0.78 < 0.79; no checked copy produced. |
| Invalid or mismatched evidence | Exit 2; inputs or identity not established. **Promotion HELD.** |

**Exercise:** In a disposable copy only, append a newline to the copy's
`candidate-checked/requirements.lock`, not the original input file. Rerun
`review` on that disposable workspace: exit 2, copied bytes do not match.
Retain the failed result and original evidence separately. Do not patch hashes
or replace captured evidence. A fresh untouched copy still reviews cleanly;
neither result is an approval. A same-named file is not the same bytes.

**Connection to L27:** reuse the named-slice and shared-evaluation discipline,
not its MAE inputs or thresholds. L27 compares paired ETA errors in minutes
(lower is better); this exercise checks *supplied aggregate accuracy*, with an
absolute two-percentage-point floor per slice. It does not establish row-level
pairing, run an evaluation, or prove where these toy scores came from. L29's
churn packet is a separate decision case; L31 uses a separate fixed-minimum
policy and positional input contract.

**Read-only walkthrough of the saved demonstration:** identify checks before
bundle creation; dependent staging; configured environment protection distinct
from the environment name; and the link between checked bytes, the same run's
review, and the final job outcome. The source snippets are illustrations, not a
reviewed production workflow. This lab cannot verify hosted dependencies,
authorized reviewers, permissions, environment rules, artifact transfer or
successful staging. Record those as **NOT RUN / NOT VERIFIED**, not inferred
from the offline flag or the contents of a local file. Hashes compare bytes;
they do not authenticate an author or approval.

See [source boundaries](SOURCE-BOUNDARIES.md) for exact local substitutions
and the saved hosted examples' remaining coverage gaps.
