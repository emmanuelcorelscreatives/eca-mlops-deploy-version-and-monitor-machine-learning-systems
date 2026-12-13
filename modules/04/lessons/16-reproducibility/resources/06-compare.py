MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 16: Reproducibility
Resource: compare.py
Purpose: Compare documented inputs, runtime, and validation behavior without treating artifact-byte equality as the only test.

import argparse
import json
import sys
from pathlib import Path


def load_record(directory):
    return json.loads((Path(directory) / 'record.json').read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('baseline')
    parser.add_argument('rebuild')
    args = parser.parse_args()
    baseline = load_record(args.baseline)
    rebuild = load_record(args.rebuild)
    config = json.loads(Path('config.json').read_text(encoding='utf-8'))
    tolerance = config['probability_tolerance']

    baseline_probabilities = baseline['positive_probabilities']
    rebuild_probabilities = rebuild['positive_probabilities']
    same_probability_count = len(baseline_probabilities) == len(rebuild_probabilities)
    maximum_probability_difference = (
        max((abs(a - b) for a, b in zip(
            baseline_probabilities, rebuild_probabilities
        )), default=0.0)
        if same_probability_count else float('inf')
    )
    checks = {
        'Recorded inputs match': baseline['inputs'] == rebuild['inputs'],
        'Recorded runtime matches': baseline['runtime'] == rebuild['runtime'],
        'Row counts match': (
            baseline['training_rows'] == rebuild['training_rows']
            and baseline['validation_rows'] == rebuild['validation_rows']
        ),
        'Predicted labels match': (
            baseline['validation_labels'] == rebuild['validation_labels']
        ),
        'Probabilities within tolerance': (
            maximum_probability_difference <= tolerance
        ),
        'Accuracy within tolerance': (
            abs(baseline['validation_accuracy'] - rebuild['validation_accuracy'])
            <= tolerance
        ),
    }
    for name, passed in checks.items():
        print(f'{name}: {"PASS" if passed else "FAIL"}')
    print(f'Baseline accuracy: {baseline["validation_accuracy"]}')
    print(f'Rebuild accuracy: {rebuild["validation_accuracy"]}')
    print(f'Maximum probability difference: {maximum_probability_difference}')
    print(f'Artifact digests match: {baseline["artifact_sha256"] == rebuild["artifact_sha256"]}')
    passed = all(checks.values())
    print('REBUILD MATCHES RECORDED BASELINE' if passed else
          'REBUILD DOES NOT MATCH BASELINE')
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())


Verified course plan date: 2026-11-04