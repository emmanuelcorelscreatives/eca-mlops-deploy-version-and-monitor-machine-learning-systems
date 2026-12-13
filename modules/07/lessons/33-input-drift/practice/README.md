# Input drift without labels (lesson 33)

Use Python 3.10+ standard library only. From a copy of this folder run:

```text
python input_drift_demo.py normal
python input_drift_demo.py shifted
```

Each period has 20 synthetic records. Normal keeps age shares unchanged and
web moves 60% to 55% (-5 percentage points). Shifted moves age 45+ from 0%
to 80% (+80 pp) and web from 60% to 20% (-40 pp).

Challenge: why can the shift not establish worse accuracy? Solution: these
are separate marginal distributions with no outcome labels. Investigate the
reference, collection changes and request population before inferring causes.
