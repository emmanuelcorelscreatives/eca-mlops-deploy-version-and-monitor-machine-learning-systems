import argparse
import csv
from datetime import date, timedelta
from pathlib import Path


def read_csv(name, columns):
    with Path(name).open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != columns:
            raise ValueError(f"Unexpected columns in {name}")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError(f"Malformed row in {name}")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--as-of", required=True)
    as_of = date.fromisoformat(parser.parse_args().as_of)

    predictions = read_csv(
        "predictions.csv",
        ["request_id", "predicted_at", "model_version", "predicted_label"],
    )
    outcomes = read_csv(
        "outcomes.csv",
        ["request_id", "actual_label", "label_available_at"],
    )

    prediction_by_id = {}
    prediction_dates = {}
    for row in predictions:
        request_id = row["request_id"]
        if not request_id or request_id in prediction_by_id:
            raise ValueError("Missing or duplicate prediction request_id")
        if row["model_version"] != "v7":
            raise ValueError("Unexpected model version")
        if row["predicted_label"] not in ("0", "1"):
            raise ValueError("Invalid predicted label")
        prediction_dates[request_id] = date.fromisoformat(row["predicted_at"])
        prediction_by_id[request_id] = row

    outcome_by_id = {}
    for row in outcomes:
        request_id = row["request_id"]
        if not request_id or request_id in outcome_by_id:
            raise ValueError("Missing or duplicate outcome request_id")
        if request_id not in prediction_by_id:
            raise ValueError("Outcome has no matching prediction")
        if row["actual_label"] not in ("0", "1"):
            raise ValueError("Invalid actual label")
        available_at = date.fromisoformat(row["label_available_at"])
        if available_at < prediction_dates[request_id]:
            raise ValueError("Outcome available before prediction")
        outcome_by_id[request_id] = row

    windows = [
        ("Oct 01-05", date(2026, 10, 1), date(2026, 10, 5)),
        ("Oct 08-12", date(2026, 10, 8), date(2026, 10, 12)),
    ]
    print(f"as_of={as_of} model_version=v7 minimum_age_days=7")
    for name, start, end in windows:
        eligible = [
            row for row in predictions
            if start <= prediction_dates[row["request_id"]] <= end
            and prediction_dates[row["request_id"]] + timedelta(days=7) <= as_of
        ]
        labeled = [
            (row, outcome_by_id[row["request_id"]])
            for row in eligible
            if row["request_id"] in outcome_by_id
            and date.fromisoformat(
                outcome_by_id[row["request_id"]]["label_available_at"]
            ) <= as_of
        ]
        correct = sum(
            prediction["predicted_label"] == outcome["actual_label"]
            for prediction, outcome in labeled
        )
        coverage = f"{len(labeled)}/{len(eligible)} ({len(labeled) / len(eligible):.1%})" if eligible else "n/a"
        accuracy = f"{correct}/{len(labeled)} ({correct / len(labeled):.1%})" if labeled else "n/a"
        print(
            f"{name}: eligible={len(eligible)} labeled={len(labeled)} "
            f"missing={len(eligible) - len(labeled)} "
            f"coverage={coverage} accuracy={accuracy}"
        )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, OverflowError) as error:
        raise SystemExit(f"Invalid outcome input: {error}")
