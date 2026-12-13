import csv
import json
import sys
from fractions import Fraction
from pathlib import Path


def recorded_fraction(value):
    return f"{value.numerator}/{value.denominator}"


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 train.py SNAPSHOT DESTINATION")
    source = Path(sys.argv[1])
    destination = Path(sys.argv[2])
    with source.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) < 2:
        raise ValueError("at least two training rows are required")
    amounts = [Fraction(row["amount"]) for row in rows]
    targets = [Fraction(row["target"]) for row in rows]
    amount_mean = sum(amounts) / len(amounts)
    target_mean = sum(targets) / len(targets)
    denominator = sum((amount - amount_mean) ** 2 for amount in amounts)
    if denominator == 0:
        raise ValueError("amount must have at least two distinct values")
    slope = sum(
        (amount - amount_mean) * (target - target_mean)
        for amount, target in zip(amounts, targets)
    ) / denominator
    intercept = target_mean - slope * amount_mean
    training_mae = sum(
        abs(slope * amount + intercept - target)
        for amount, target in zip(amounts, targets)
    ) / len(amounts)
    artifact = {
        "model_type": "one_feature_linear_regression",
        "training_rows": len(rows),
        "slope": recorded_fraction(slope),
        "intercept": recorded_fraction(intercept),
        "training_mae": recorded_fraction(training_mae),
        "probe_amount": "5/1",
        "probe_prediction": recorded_fraction(slope * 5 + intercept),
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
