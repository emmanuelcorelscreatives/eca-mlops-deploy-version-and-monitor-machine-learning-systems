# 25. Challenge and review: Prediction service and tests

[Course index](../../../../README.md)

## Learning objective

Show that incompatible features are caught and a missing model causes a clear service failure.

## Materials

- [Failure-mode review case](resources/01-Failure-mode-review-case.txt) — A concrete FastAPI review example and runnable tests to adapt to the previously packaged service’s actual contract and artifact.
- [Container fault and evidence record](resources/02-Container-fault-and-evidence-record.txt) — Repeat the missing-artifact check on the packaged image and preserve observed outcomes without altering the known-good artifact.

## Check your understanding

Incompatible features fail checks, and an unloaded model cannot appear healthy.

## Next lesson

Next, automate the checks that a candidate must pass.
