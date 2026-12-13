# 23. Failure behavior

[Course index](../../../../README.md)

## Learning objective

Make malformed requests and unavailable model artifacts produce clear non-success outcomes.

## Materials

- [Failure-behavior demonstration files](resources/01-Failure-behavior-demonstration-files.txt) — Provide a runnable, small FastAPI service whose invalid requests and unavailable artifact have distinct non-success responses.
- [Failure-behavior terminal walkthrough](resources/02-Failure-behavior-terminal-walkthrough.txt) — Exercise a valid request, two invalid requests, unavailable-model readiness and prediction, and restoration.

## Check your understanding

The service does not report false success when input or model loading fails.

## Next lesson

Next, package the API and its checks in a container.
