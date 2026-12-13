# L30–31: Bind the checks, review and staging handoff

This supplement implements the **handoff logic** for the saved hosted route:
checks bind the candidate and evaluation, review identifies the checked
package, and the staging consumer uses that same package. It does not replace
the earlier held-promotion lab or run the historical hosted workflow. The
only executable staging entry point is a read-only dry-run. No transport,
decision file, registry, scan, model execution or pointer update is included.

## Prerequisites and inputs

Use Python 3.10+ standard library and a writable disposable copy of this
folder. No elevated privileges, Git tooling, accounts, tokens or installs.
The workspace must be under your control; do not inspect arbitrary packages
or directories being changed by another process. The CLI reads only small
local files (at most 1 MiB each) and does not deserialize model bytes.

| Input | Binding |
| --- | --- |
| `inputs/` | Exact eight members: candidate and baseline manifests and evaluations, candidate input schema, serving contract, dependency lock and inert `model.bytes`. Candidate bytes must match its manifest. |
| `context.json` | External expected repository, workflow, commit, run ID, attempt, staging environment, triggering actor, evaluation set digest and required slice names. |
| `checked/` | The same eight members plus canonical `gate.json`. No extra member, replacement checkout or retraining. |
| `review-test-data.json` | External **test data** for one effective review, including matching repository/workflow/commit/run/attempt/environment, separate reviewer, rationale and exact package fingerprint. Not a hosted response or genuine decision. |

Both evaluations must identify their model version, artifact digest and
manifest bytes and use the expected evaluation-set identity and slices.
Overall accuracy cannot decrease; each slice can decline by at most two
absolute points. The fixture uses aggregate accuracy, not L27's paired MAE.
A declared evaluation-set digest is a binding field, not evidence here that
an evaluation ran. The baseline model is a comparison reference, not a
bundled artifact. `requirements.lock` is retained and bound, not installed.

## Run the local exercise

From the copied folder, run these separately. Replace `CONTEXT_SHA` and
`REVIEW_SHA` with the printed test pins (leave the original fixture and pins
unchanged during fault exercises):

```text
python -B exercise.py work
python -B bound_route.py check work/inputs --context work/context.json --context-sha256 CONTEXT_SHA
python -B bound_route.py stage-dry-run work/checked --context work/context.json --context-sha256 CONTEXT_SHA --review work/review-test-data.json --review-sha256 REVIEW_SHA
```

The generator needs a **new** directory. It writes only learner fixtures.
`check` prints the deterministic gate record; `stage-dry-run` reads a
snapshot, checks exact member names and recomputes the gate, then checks the
review against the package and context. It returns a receipt for the exact
immutable byte selection internally, rather than returning a path to reopen.
The CLI prints only the receipt. Expected: exit 0 and `DRY_RUN_MATCH`, with
`authorization_verified: false` and `promotion: HELD`. Nothing stages.
Rural .79 equals the allowed floor of .81 − .02; overall .82 exceeds .81.

### Challenge and solution

Open `work/expected-results.json`. Pair each rejected input with its own
reason. Then copy `work` to a new disposable folder, append a newline to the
copy's `checked/requirements.lock`, and run `stage-dry-run` there with the
unchanged external fixtures and pins. Expect exit 1: gate bytes differ from
recomputed evidence. Keep the negative result; do not update the pins or
patch gate/review files to obtain a pass.

The built-in rejection cases also cover rural .78, reversed feature order,
a report for another model or evaluation set, changed model bytes, review
for another run/attempt/commit/package, a pending review, self-review and
missing rationale. Explain why each is independent of the overall score.
The lock change preserves its meaning but changes its identity: even a newly
computed passing gate would describe different bytes than the reviewed set.
The unchanged baseline is `baseline-30`; compare `baseline.json` bytes before
and after. This shows the local pointer was not written, not that a hosted
job was skipped. No stage step is permitted by this exercise.

## Hosted integration boundary (read only; not an activation guide)

The saved L30 order is **checks → retained checked package → protected human
review → dependent staging consumer**. The pure interfaces `gate()` and
`prepare_stage()` implement the comparison and binding at those boundaries.
A future, separately authorized adapter must obtain run context independently
from the package, enforce trusted checked-artifact provenance, and establish
the **current effective** authorized review for that exact package and run
attempt. The legacy history response alone is not assumed to provide a
package digest, a reliable final decision, or a reviewer allowlist. If the
protected environment and independently trusted evidence cannot establish
all of that, stop; do not synthesize missing fields. A typed reviewer, local
hash pin or matching receipt does not authenticate a principal. Verify real
test result and staging job outcome separately. In a future authorized
implementation the consumer would use the returned byte snapshot, not
re-open a mutable input path, and would need its own guarded transport and
write controls. None are provided or verified here. Do not enable the saved
workflow or exercise its staging writer for this lab.
