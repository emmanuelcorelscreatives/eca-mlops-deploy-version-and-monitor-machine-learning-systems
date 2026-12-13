# Post-change monitoring review (lesson 46)

Copy this folder to a writable workspace. Python 3.10+ standard library only.
Run `python review.py` from the copy. Fictional equal-length windows, not live
telemetry:

| Metric | Before (v1) | After (v2) |
| --- | --- | --- |
| Server errors | 5/1,000 (0.5%) | 36/1,200 (3.0%) |
| Recorded p95 | 180 ms | 260 ms |
| Missing income among captured inputs | 1.0% | 8.0% |
| Partner-channel share | 20.0% | 40.0% |
| Label coverage | 720/800 (90.0%) | 96/960 (10.0%) |
| Accuracy among matched | 648/720 (90.0%) | 72/96 (75.0%) |

Challenge: give separate actions for serving, data and label owners. Solution:
investigate errors and latency; check feed/channel changes; reconcile label
arrival for the 864 unmatched after requests. Do not attribute the service
change to the model or infer 75% full-cohort accuracy. Window p95 values
cannot be combined into a pooled percentile.

On disposable copies, duplicate an after row or set correct above matched:
each must fail before printing a report. Set both after matched and correct
to zero: coverage is 0.0%, matched accuracy n/a. No deployment is involved.
