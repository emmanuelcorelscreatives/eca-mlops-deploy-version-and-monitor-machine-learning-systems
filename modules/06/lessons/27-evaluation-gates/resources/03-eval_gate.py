MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 27: Evaluation gates
Resource: eval_gate.py
Purpose: Validate paired evaluation inputs, calculate overall and slice errors, and return a pipeline-usable gate status.

import json
import math
import sys


def load(filename):
    with open(filename, encoding="utf-8") as handle:
        return json.load(handle)


def index_rows(document, policy):
    if document["eval_set"] != policy["eval_set"]:
        raise ValueError("evaluation-set name differs from policy")
    rows = document["rows"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("rows must be a nonempty list")
    indexed = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each row must be an object")
        case_id = row["id"]
        slice_name = row["slice"]
        if not isinstance(case_id, str) or not case_id:
            raise ValueError("case identifier is missing or invalid")
        if slice_name not in policy["slices"]:
            raise ValueError(f"unrecognized slice in {case_id}")
        for field in ("actual", "prediction"):
            value = row[field]
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError(f"{field} is not a finite number in {case_id}")
        if case_id in indexed:
            raise ValueError(f"duplicate case identifier: {case_id}")
        indexed[case_id] = row
    for slice_name in policy["slices"]:
        count = sum(row["slice"] == slice_name for row in indexed.values())
        if count < policy["min_rows_per_slice"]:
            raise ValueError(f"too few cases in {slice_name}: {count}")
    return indexed


def compare(baseline, candidate):
    if baseline.keys() != candidate.keys():
        raise ValueError("case identifiers differ or cases are missing")
    for case_id in baseline:
        for field in ("actual", "slice"):
            if baseline[case_id][field] != candidate[case_id][field]:
                raise ValueError(f"{field} differs for {case_id}")


def mae(rows):
    return sum(
        abs(row["actual"] - row["prediction"]) for row in rows
    ) / len(rows)


def main():
    if len(sys.argv) != 4:
        print("usage: python3 eval_gate.py POLICY BASELINE CANDIDATE", file=sys.stderr)
        return 2
    try:
        policy = load(sys.argv[1])
        if policy["metric"] != "mae_minutes":
            raise ValueError("unsupported metric")
        baseline = index_rows(load(sys.argv[2]), policy)
        candidate = index_rows(load(sys.argv[3]), policy)
        compare(baseline, candidate)
        checks = [("overall", list(baseline.values()),
                   list(candidate.values()), policy["max_overall_regression"])]
        for slice_name in policy["slices"]:
            base_rows = [row for row in baseline.values()
                         if row["slice"] == slice_name]
            candidate_rows = [row for row in candidate.values()
                              if row["slice"] == slice_name]
            checks.append((slice_name, base_rows, candidate_rows,
                           policy["max_slice_regression"]))
        all_pass = True
        for name, base_rows, candidate_rows, allowance in checks:
            base_error = mae(base_rows)
            candidate_error = mae(candidate_rows)
            limit = base_error + allowance
            passed = candidate_error <= limit
            all_pass = all_pass and passed
            verdict = "PASS" if passed else "FAIL"
            print(f"{name}: baseline={base_error:.4f} "
                  f"candidate={candidate_error:.4f} "
                  f"limit={limit:.4f} {verdict}")
        print("GATE PASS" if all_pass else "GATE FAIL")
        return 0 if all_pass else 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"GATE FAIL: invalid evaluation input: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())


Verified course plan date: 2026-11-04