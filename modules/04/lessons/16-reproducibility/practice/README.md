# Rebuild the documented pipeline

## Open the complete input folder

This folder contains `training.csv`, `validation.csv`, `config.json`,
`requirements.txt`, `train.py` and `compare.py`. Keep all six together. The
training script resolves its inputs beside itself; the comparison script reads
`config.json` from the current directory. Run every lesson command **from this
folder**, not the lesson root or `resources/`.

From the extracted ZIP or Git repository root:

```bash
cd modules/04/lessons/16-reproducibility/practice
```

The CSV, configuration and requirements copies here contain only their original
payloads. The separate [original handouts](../README.md#materials) include titles,
purpose text and a date footer: do not copy those envelopes over these inputs.

## Setup, exercise and expected results

Use **Python 3.11** and its matching virtual-environment support. See the
[Ubuntu prerequisite](../../../../../README.md#ubuntu-prerequisite-for-virtual-environments).
Python 3.12's venv support does not supply Python 3.11. Follow the existing
[Run commands](../resources/07-Run-commands.txt) from this folder to create the
lesson environment and install the five pinned dependencies. Stop if Python
3.11 or the exact packages are unavailable; do not substitute another runtime.

Keep the input files unchanged for the first two builds. Train separately into
`baseline` and `rebuild`, then run `python compare.py baseline rebuild`.
Each completed directory should contain `model.joblib` and `record.json`.
The records should report 12 training rows and 4 validation rows. All six
comparison checks must pass for `REBUILD MATCHES RECORDED BASELINE` and exit 0.
Inspect actual scores, probabilities and digests: none are supplied as fixed
answers. Artifact digest equality is printed but is not itself a pass condition.
An existing output directory is refused; never overwrite the baseline to retry.
Load only the locally created, trusted model artifacts.

For the configuration-change exercise in the Run commands handout, change only
`seed` from 17 to 18, build into `trial`, and compare baseline against trial.
Expect `Recorded inputs match: FAIL`, `REBUILD DOES NOT MATCH BASELINE`, exit 1:
changing the configuration bytes changes the recorded input digest even if all
predictions happen to match. Preserve baseline/rebuild, keep trial separate, and
restore the original configuration after the exercise.

## Review the result

The solution is to inspect input digests, recorded runtime, row counts, predicted
labels, probabilities and accuracy separately, not equate a matching accuracy
with repeatability. If a normal rebuild fails a check, investigate that check;
do not edit records or tolerances to force a pass. A seed change is a different
experiment, not a repeated recipe. The original scripts implement the model and
comparison unchanged; this folder supplies their required inputs.
