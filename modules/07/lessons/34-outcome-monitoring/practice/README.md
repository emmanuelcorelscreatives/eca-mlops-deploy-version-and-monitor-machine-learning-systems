# Delayed label cutoffs (lesson 34)

Copy this folder to a writable workspace. Python 3.10+ standard library only.
Run from the copy:

```text
python outcome_monitor.py --as-of 2026-10-20
python outcome_monitor.py --as-of 2026-10-24
```

| Cutoff | Prediction window | Eligible | Labeled | Correct among labeled |
| --- | --- | --- | --- | --- |
| Oct 20 | Oct 01–05 | 5 | 4 | 3/4 (75.0%) |
| Oct 20 | Oct 08–12 | 5 | 2 | 1/2 (50.0%) |
| Oct 24 | Oct 01–05 | 5 | 4 | 3/4 (75.0%) |
| Oct 24 | Oct 08–12 | 5 | 3 | 2/3 (66.7%) |

Challenge: trace P108. Its prediction is seven days old by Oct 20, but the
label arrives Oct 22. Solution: the matched subset gains a correct label;
there is no new inference. Neither percentage is full-cohort accuracy and
label arrival may be non-random. A cutoff of Oct 01 has no eligible requests:
coverage and accuracy are n/a, not zero. Duplicate or unmatched outcome IDs
are errors, not extra matches. Keep separate outputs for each cutoff.
