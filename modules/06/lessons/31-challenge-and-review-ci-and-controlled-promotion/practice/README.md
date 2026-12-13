# L31 — Two separate rejections; keep the pointer held

Copy this folder to a fresh writable workspace. Use Python 3.10+ standard
library; no Git repository, credentials, hosted runner or deployment. Open
`staging/current.json` first and record `baseline-30`. Run each line separately
in the copy; both commands are supposed to exit 1:

```text
python check_gate.py quality
python check_gate.py compatibility
```

| Input | Quality check | Positional contract | Expected |
| --- | --- | --- | --- |
| `candidate-quality.json` | 0.82 ≥ 0.80, 0.70 < 0.75 | `age, balance` matches | Reject `slice_accuracy` only |
| `candidate-compatibility.json` | 0.82 ≥ 0.80, 0.78 ≥ 0.75 | `balance, age` differs | Reject `features` only |

Read `evidence/quality.json` and `evidence/compatibility.json`. Both name
`candidate-31`, but the input SHA-256 differs; do not pair one report with the
other input. Policy and before/after pointer hashes should match across both.
Read `staging/current.json` again: it is byte-for-byte unchanged. The checker
has no promotion action, even if an input meets all technical checks; it
never writes the pointer. A malformed setup returns 2; it is not a demonstrated
threshold or compatibility rejection. If an evidence filename already exists,
make a fresh copy instead of overwriting your earlier result.

**Exercise/solution:** fill one row per attempt with input digest, threshold or
feature order, failed check, exit code, report path and before/after pointer
hash. The first report isolates quality because the contract matches. The
second isolates compatibility because both scores meet the minima. Compare the
exact sequence, not just the set of names. The fixture scores are source data,
not measurements made by these commands.

If using the saved worksheet, mark hosted workflow run, job statuses and branch
history **NOT RUN / NOT OBSERVED**. Do not write “stage skipped”: what you
observed was a local rejection and a local pointer that did not change. On
paper, identify the required dependency in the original demonstration and why
retaining failure evidence is not permission to advance a candidate. Do not
activate the saved workflow, change protections or exercise its staging writer.
