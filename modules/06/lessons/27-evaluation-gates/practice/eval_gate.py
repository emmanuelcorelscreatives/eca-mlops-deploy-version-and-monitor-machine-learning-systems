import json
import math
import sys


def load(filename):
    with open(filename, encoding="utf-8") as handle:
        return json.load(handle)


def validate_policy(policy):
    if not isinstance(policy, dict) or policy.get("metric") != "mae_minutes":
        raise ValueError("unsupported metric or policy object")
    if not isinstance(policy.get("eval_set"), str) or not policy["eval_set"].strip():
        raise ValueError("policy needs an evaluation-set name")
    slices = policy.get("slices")
    if (not isinstance(slices, list) or not slices
            or any(not isinstance(name, str) or not name.strip() for name in slices)
            or len(set(slices)) != len(slices)):
        raise ValueError("policy slices must be unique nonempty names")
    minimum = policy.get("min_rows_per_slice")
    if type(minimum) is not int or minimum < 1:
        raise ValueError("minimum slice coverage must be a positive integer")
    for field in ("max_overall_regression", "max_slice_regression"):
        value = policy.get(field)
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError("regression allowances must be finite nonnegative numbers")


def index_rows(document, policy):
    if not isinstance(document, dict):
        raise ValueError("evaluation document must be an object")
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
        if not isinstance(slice_name, str) or slice_name not in policy["slices"]:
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
    try:
        error = math.fsum(abs(row["actual"] - row["prediction"]) / len(rows) for row in rows)
    except OverflowError as exc:
        raise ValueError("metric overflow") from exc
    if not math.isfinite(error):
        raise ValueError("metric overflow")
    return error


def main():
    if len(sys.argv) != 4:
        print("usage: python3 eval_gate.py POLICY BASELINE CANDIDATE", file=sys.stderr)
        return 2
    try:
        policy = load(sys.argv[1])
        validate_policy(policy)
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
        output = []
        for name, base_rows, candidate_rows, allowance in checks:
            base_error = mae(base_rows)
            candidate_error = mae(candidate_rows)
            limit = base_error + allowance
            if not math.isfinite(limit):
                raise ValueError("metric limit overflow")
            passed = candidate_error <= limit
            all_pass = all_pass and passed
            verdict = "PASS" if passed else "FAIL"
            output.append(f"{name}: baseline={base_error:.4f} "
                  f"candidate={candidate_error:.4f} "
                  f"limit={limit:.4f} {verdict}")
        print("\n".join(output))
        print("GATE PASS" if all_pass else "GATE FAIL")
        return 0 if all_pass else 1
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        print(f"GATE FAIL: invalid evaluation input: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())


