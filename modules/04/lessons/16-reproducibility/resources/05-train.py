MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 16: Reproducibility
Resource: train.py
Purpose: Rebuild the saved pipeline and write an inspectable record for each run.

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline


ROOT = Path(__file__).resolve().parent
INPUT_FILES = (
    'training.csv',
    'validation.csv',
    'config.json',
    'requirements.txt',
    'train.py',
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    with path.open(newline='', encoding='utf-8') as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f'No rows in {path}')
    features = [
        [float(row[name]) if row[name] != '' else float('nan')
         for name in ('sensor_a', 'sensor_b')]
        for row in rows
    ]
    labels = [int(row['label']) for row in rows]
    return features, labels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    output = ROOT / args.out
    if output.exists():
        raise FileExistsError(f'Output already exists: {output}')

    config = json.loads((ROOT / 'config.json').read_text(encoding='utf-8'))
    x_train, y_train = read_rows(ROOT / 'training.csv')
    x_validation, y_validation = read_rows(ROOT / 'validation.csv')

    model = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('forest', RandomForestClassifier(
            n_estimators=config['trees'],
            random_state=config['seed'],
            n_jobs=1,
        )),
    ])
    model.fit(x_train, y_train)

    output.mkdir()
    artifact = output / 'model.joblib'
    joblib.dump(model, artifact)
    # Load only this locally created, trusted artifact.
    saved_model = joblib.load(artifact)
    labels = [int(value) for value in saved_model.predict(x_validation)]
    classes = list(saved_model.named_steps['forest'].classes_)
    positive_index = classes.index(1)
    probabilities = [
        float(row[positive_index])
        for row in saved_model.predict_proba(x_validation)
    ]
    accuracy = sum(
        predicted == actual
        for predicted, actual in zip(labels, y_validation)
    ) / len(y_validation)

    record = {
        'inputs': {name: digest(ROOT / name) for name in INPUT_FILES},
        'runtime': {
            'python': sys.version.split()[0],
            'platform': platform.platform(),
            'installed_packages': subprocess.check_output(
                [sys.executable, '-m', 'pip', 'freeze'], text=True
            ).splitlines(),
        },
        'training_rows': len(y_train),
        'validation_rows': len(y_validation),
        'validation_labels': labels,
        'positive_probabilities': probabilities,
        'validation_accuracy': accuracy,
        'artifact_sha256': digest(artifact),
    }
    (output / 'record.json').write_text(
        json.dumps(record, indent=2, sort_keys=True) + '\n',
        encoding='utf-8',
    )
    print(f'Wrote {artifact} and {output / "record.json"}')
    print(f'Validation accuracy: {accuracy}')


if __name__ == '__main__':
    main()


Verified course plan date: 2026-11-04