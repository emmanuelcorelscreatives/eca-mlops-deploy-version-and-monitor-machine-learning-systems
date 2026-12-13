# 38. Version routing

[Course index](../../../../README.md)

## Learning objective

Identify the serving artifact for a response or request trace.

## Materials

- [artifacts/model-v1.json](resources/01-artifacts-model-v1.json) — First example inference artifact.
- [artifacts/model-v2.json](resources/02-artifacts-model-v2.json) — Second example inference artifact with a distinct identity and calculation.
- [request.json](resources/03-request.json) — The same request body for both local predictions.
- [service.py](resources/04-service.py) — Local prediction service that selects an artifact at startup and records the artifact used for each prediction.
- [trace_lookup.py](resources/05-trace_lookup.py) — Look up a saved response by request ID and check its recorded artifact identity.
- [Version routing practice](resources/06-Version-routing-practice.txt) — Reproduce the local request-to-artifact lookup.

## Runnable local practice

Follow [Trace a response to the serving artifact](../../../../LOCAL-LABS.md#trace-a-response-to-the-serving-artifact) for setup, expected results, and checks.

## Check your understanding

A prediction can be traced to the version that served it.

## Next lesson

Next, restore a compatible known-good model and configuration.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [trace_lookup.py](practice/trace_lookup.py)
- [service.py](practice/service.py)
