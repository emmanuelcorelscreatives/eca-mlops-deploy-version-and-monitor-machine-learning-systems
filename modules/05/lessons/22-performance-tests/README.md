# 22. Performance tests

[Course index](../../../../README.md)

## Learning objective

Measure service latency, throughput, and resource use under a documented test workload.

## Materials

- [perf/benchmark.py](resources/01-perf-benchmark.py) — Run a documented, closed-loop prediction workload and save request timing, successful throughput, and one service process’s resource observations.
- [Performance run conditions](resources/02-Performance-run-conditions.txt) — Keep service configuration and interpretation details that cannot be inferred from the benchmark output.

## Check your understanding

You have performance observations tied to a known workload.

## Next lesson

Next, make missing artifacts and malformed inputs fail visibly.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [benchmark.py](practice/perf/benchmark.py)
