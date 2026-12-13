# MLOps local labs

Use Python 3.10+ for the standard-library labs (tested with 3.12.3). Lesson 24
additionally uses the pinned direct dependencies in its `requirements.txt`.
Use only synthetic inputs. Copy each `practice/` folder to its own fresh,
writable workspace, and run its commands **from the copy**. Keep fault and
success evidence separate. The existing `resources/` files are original
lesson handouts; when paths or commands differ, use this guide for the local
repo exercises. No live deploy, cloud account, or Docker is required for the
checks below. These are not production validation or security attestations.

Run the repo's bounded checks from the repository root:

```sh
python -B -m unittest discover -s tests -v
```

## Versioning and deterministic rebuild

Lesson 18 supplies `train.py`, `workflow.py`, `lineage.txt` and `data/snapshot.csv`.
Run `python workflow.py baseline` then `python workflow.py rebuild`. Inspect
`manifest.json` and `verification.json`: slope `2/1`, intercept `1/1`, training
MAE `0/1`, probe at amount 5 gives `11/1`, and both bytes and fields match. This
is reproducibility evidence, not a held-out accuracy claim. Keep the original
snapshot, code, environment and lineage files the manifest names.

## Changed-input challenge

Use the lesson 18 copy and retain a separate copy of `data/snapshot.csv`. In the
working snapshot change the line `4,9` to `4,10`. Run `python workflow.py rebuild`
and save the failed command output separately: exit 1, `recorded file changed:
data`. Do not treat the previous `verification.json` as a new result; this
failure occurs before a new rebuild. Restore the exact original bytes and rerun:
`status: match`, with the manifest unchanged. An intentional changed input
belongs in a new baseline, not in an edited manifest for an old one.

## Prediction-service contract tests

Lesson 24 includes the complete service example (application, data generator,
contract, tests, Dockerfile). Use a disposable Python environment. On Ubuntu,
check the [virtual-environment prerequisite](README.md#ubuntu-prerequisite-for-virtual-environments) first. In the copy:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python make_fixture.py
python -m pytest -q
```

Tests use FastAPI's in-process test client without binding a port. Expect 20
passing cases, including valid boundaries, wrong types/ranges, non-finite JSON
numbers, extra input, and failure at startup with a missing artifact. Valid
predictions return a binary `label` and a probability in `[0,1]`; rejected input
returns HTTP 422 with no prediction. Use only the fixture you generated yourself:
joblib deserialization of untrusted files is unsafe. Dockerfile/hosted steps in
the original lessons are separate and aren't exercised by this local route.

## Normal versus shifted windows

From the lesson 36 practice copy run `python monitor.py normal` then
`python monitor.py shifted`. The script retains the input CSVs; evaluate the
reports in a fresh copy if you intentionally change any data. The normal
window clears the distribution threshold; the shifted window flags both missing
input and distribution review. Only 3/7 accepted shifted requests have labels
(42.9%); don't use the shift itself to claim quality loss.

## Review a misleading report

Read the lesson 37 `draft_report.txt` before running `python review_check.py`.
Explain which populations support each conclusion. Expected: 8 usable / 10
logged, reference high-age share 2/10 vs usable traffic 5/8, labels 3/8 (37.5%),
and 2/3 correct among matched labels (66.7%). Three labels are too few to claim
confirmed degradation from the earlier 80/100; investigate the input shift and
the missing/out-of-range rows, and seek more outcome coverage before deciding
whether to retrain. Duplicate request IDs and non-binary labels are rejected.

## Trace a response to the serving artifact

Lesson 38 includes two JSON artifacts and `request.json`. Run
`python service.py artifacts/model-v1.json` in one terminal. It prints a JSON
port record (loopback, auto-selected). In a second terminal in the same copy:

```sh
# Replace PORT with this service's printed port.
curl --noproxy '*' -sS --json @request.json http://127.0.0.1:PORT/predict -o response-v1.json
python trace_lookup.py response-v1.json
```

Stop the service with Ctrl+C. Repeat with `artifacts/model-v2.json`, the
**new** printed port, and output `response-v2.json`. Stop it afterward. Expect
9 and 13 respectively for `x=4`, different artifact digests, and the saved v1
response still traceable through `requests.jsonl` after v2 runs.

## Configuration-only recovery challenge

From the lesson 43 practice copy run the four steps in order:

```sh
python rollback_lab.py prepare
python rollback_lab.py check failed     # intentional exit 2
python rollback_lab.py repair
python rollback_lab.py check restored
python rollback_lab.py report
```

Before repair, health and prediction return 503 despite the claimed baseline
version. Diagnose the `income_usd` config vs `income` artifact mismatch. The
solution changes only the feature mapping, retaining the original failed report
and the same artifact SHA-256. Restored health is 200, invalid input 422, and
valid `{"income": 50.0}` returns score 0.75 from `baseline-v1`. `report` must
say `complete: true`. A failed phase is evidence, not something to overwrite.

## Coherent controlled-update capstone

Copy lesson 48 `practice/`. It starts with only `capstone.py`, creates small
synthetic CSV snapshots, and uses a two-feature nearest-centroid model. Do not
run parallel commands in a single workspace. Run one line at a time so you
can record the expected negative separately:

```sh
python capstone.py init
python capstone.py build
python capstone.py gate --bad-digest     # intentional exit 1; verify the reason
python capstone.py gate
python capstone.py approve --actor exercise-reviewer
python capstone.py exercise
python capstone.py monitor
python capstone.py accept
```

| Evidence | What to verify |
| --- | --- |
| `evidence/02_versions.json` | Training snapshot, code, contract, environment and artifact identities. |
| `evidence/04_rejected.json` | Expected digest mismatch; v1 stays selected. |
| `evidence/05_passed.json` | Both models score 4/4 on the same tiny holdout; v2 itself passes staged service checks (not just v1). The gate does not select v2. |
| `evidence/06_decision.json` | Actor/time and exact candidate and gate digests. Changed holdout or manifest blocks approval. |
| `evidence/08_recovery.json` | v2 verified before the fault, incompatible selection yields 503 on health and prediction, then v1 health 200, known prediction 1 with the v1 digest, invalid input 422. |
| `evidence/07_monitor.json` | Before acceptance: 3 accepted, 3 invalid, 1 unavailable; high vibration is 3/3 among accepted vs 3/6 in the reference. No labels or realized performance. Acceptance adds a probe and refreshes the report. |
| `evidence/09_acceptance.json` | Current v1 selection and repeated probes; digests bind the reviewed evidence. |

All release selections and approvals are simulated local state; there is no
external action. Gate and recovery use short-lived loopback servers. For an
optional manual probe, run `python capstone.py serve` and then
`python capstone.py probe --port PORT` in a second terminal with the printed
port; stop the server afterward. It appends to the request log. Refresh
`monitor` and rerun `accept` after a manual probe if you intend to use the
updated evidence. Keep the artifacts, manifests, snapshots, configuration and
requests together. Use a new workspace for a fresh full run.

## Independent review and recovery replay

Give a reviewer the submitted workspace and commit, plus a fresh copy of the
lesson 48 practice folder. First check the exact candidate, gate and approval
links and compare the recovery digest to the baseline manifest. Next replay
the sequence in the fresh copy. For a negative check, modify the holdout
**after** `gate` but **before** `approve`: approval should fail with a stale
or mismatched gate and not write a decision. Do not edit stored digests to
force a pass. Preserve the discrepancy and repeat from a clean workspace.
The narrow conclusion is local service and rollback behavior with synthetic
data; holdout size, lack of real outcomes, and simulated approval remain
handover limits.

## Offline evaluation and monitoring cluster

These labs share a review sequence, not data or model identities: check paired
quality before release, examine input distributions separately from outcomes,
then review post-change evidence with the correct denominators. Each practice
folder can be copied and used independently with Python 3.10+ (tested on 3.12.3).

- [Lesson 27: Paired evaluation gate](modules/06/lessons/27-evaluation-gates/practice/README.md)
- [Lesson 33: Input drift without labels](modules/07/lessons/33-input-drift/practice/README.md)
- [Lesson 34: Delayed label cutoffs](modules/07/lessons/34-outcome-monitoring/practice/README.md)
- [Lesson 46: Post-change monitoring review](modules/09/lessons/46-monitoring-review/practice/README.md)

Run only this cluster's checks from the repo root with
`python -B -m unittest discover -s tests -p test_offline_monitoring.py -v`.
No services, network calls, external packages, or deployments are needed.

## Approval evidence and held promotion

- [L29: Record the supplied decision](modules/06/lessons/29-approval-evidence/practice/README.md)
- [L30: Verify a checked local evidence copy](modules/06/lessons/30-guided-build-ci-and-controlled-promotion/practice/README.md)
- [L31: Keep the pointer unchanged on two independent rejections](modules/06/lessons/31-challenge-and-review-ci-and-controlled-promotion/practice/README.md)

These are separate cases. None grants authorization or triggers hosted CI,
registry, staging or deployment. Run just their checks with
`python -B -m unittest discover -s tests -p test_held_promotion.py -v`.
