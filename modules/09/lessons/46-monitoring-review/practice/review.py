"""Offline review of synthetic aggregate counts, not production telemetry."""
import csv
import math

COLUMNS = {
    "service.csv": ["window", "artifact", "requests", "server_errors", "p95_ms", "cpu_peak_pct"],
    "inputs.csv": ["window", "captured_inputs", "missing_income", "partner_channel"],
    "outcomes.csv": ["window", "eligible", "matched_labels", "correct"],
}


def read_windows(filename):
    with open(filename, newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != COLUMNS[filename]:
            raise ValueError(f"{filename}: unexpected columns")
        result = {}
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{filename}: malformed row")
            name = row["window"]
            if name not in ("before", "after") or name in result:
                raise ValueError(f"{filename}: duplicate or unknown window")
            for field, value in row.items():
                if field in ("window", "artifact"):
                    if not value.strip():
                        raise ValueError(f"{filename}: blank {field}")
                elif field in ("p95_ms", "cpu_peak_pct"):
                    number = float(value)
                    if not math.isfinite(number) or number < 0 or (field == "cpu_peak_pct" and number > 100):
                        raise ValueError(f"{filename}: invalid {field}")
                elif not value.isascii() or not value.isdecimal():
                    raise ValueError(f"{filename}: {field} must be a nonnegative integer")
            result[name] = row
    if set(result) != {"before", "after"}:
        raise ValueError(f"{filename}: both windows are required")
    return result


def pct(part, whole):
    return f"{100 * int(part) / int(whole):.1f}" if int(whole) else "n/a"


def validate_counts(s, i, o):
    if int(s["server_errors"]) > int(s["requests"]):
        raise ValueError("server errors exceed requests")
    if any(int(i[key]) > int(i["captured_inputs"]) for key in ("missing_income", "partner_channel")):
        raise ValueError("input subset exceeds captured inputs")
    if not int(o["correct"]) <= int(o["matched_labels"]) <= int(o["eligible"]):
        raise ValueError("outcome subsets must satisfy correct <= matched <= eligible")


def main():
    service = read_windows("service.csv")
    inputs = read_windows("inputs.csv")
    outcomes = read_windows("outcomes.csv")
    # Validate every window before printing any apparent success.
    for window in ("before", "after"):
        validate_counts(service[window], inputs[window], outcomes[window])
    for window in ("before", "after"):
        s, i, o = service[window], inputs[window], outcomes[window]
        print(f"{window} service: artifact={s['artifact']} requests={s['requests']} "
              f"server_error_pct={pct(s['server_errors'], s['requests'])} "
              f"p95_ms={s['p95_ms']} cpu_peak_pct={s['cpu_peak_pct']}")
        print(f"{window} inputs: captured={i['captured_inputs']} "
              f"missing_income_pct={pct(i['missing_income'], i['captured_inputs'])} "
              f"partner_channel_pct={pct(i['partner_channel'], i['captured_inputs'])}")
        print(f"{window} outcomes: eligible={o['eligible']} matched={o['matched_labels']} "
              f"label_coverage_pct={pct(o['matched_labels'], o['eligible'])} "
              f"matched_accuracy_pct={pct(o['correct'], o['matched_labels'])} "
              f"unmatched={int(o['eligible']) - int(o['matched_labels'])}")
    print("Synthetic equal-length windows. Different artifact labels do not identify a cause.")
    print("Matched-subset accuracy is not full-cohort performance; inspect label coverage.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Invalid review input: {error}")
