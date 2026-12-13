MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 19: Challenge and review: Data and model versioning
Resource: versioning_challenge.py
Purpose: Creates a small recorded baseline, makes one controlled training-data change, attempts rebuild comparisons, retains the first failed comparison, and safely restores the example input.

import csv
import hashlib
import io
import json
import sys
from pathlib import Path

ROOT = Path('challenge_lab')
SCRIPT = Path(__file__)
BASE_DATA = b'feature,label\n1,0\n2,0\n8,1\n9,1\n'
CHANGED_DATA = b'feature,label\n1,0\n2,0\n8,1\n11,1\n'
BASE_CONFIG = b'{"feature_scale": 1.0}\n'
INPUT_FIELDS = ('data_sha256', 'config_sha256', 'code_sha256', 'python_minor', 'baseline_artifact_file_sha256')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    return digest(path.read_bytes())


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode('utf-8')


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def python_minor():
    return f'{sys.version_info.major}.{sys.version_info.minor}'


def build():
    config = json.loads((ROOT / 'train_config.json').read_text(encoding='utf-8'))
    scale = float(config['feature_scale'])
    text = (ROOT / 'training_data.csv').read_text(encoding='utf-8')
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != ['feature', 'label']:
        raise ValueError('Expected CSV columns: feature,label')
    groups = {}
    for row in reader:
        label = str(int(row['label']))
        groups.setdefault(label, []).append(float(row['feature']) * scale)
    if set(groups) != {'0', '1'}:
        raise ValueError('Expected training examples for labels 0 and 1')
    centroids = {label: sum(values) / len(values) for label, values in groups.items()}
    return json_bytes({'model_type': 'one_feature_centroid', 'feature_scale': scale, 'centroids': centroids})


def manifest():
    return json.loads((ROOT / 'baseline_manifest.json').read_text(encoding='utf-8'))


def init():
    ROOT.mkdir(exist_ok=False)
    (ROOT / 'training_data.csv').write_bytes(BASE_DATA)
    (ROOT / 'train_config.json').write_bytes(BASE_CONFIG)
    artifact = build()
    (ROOT / 'baseline_model.json').write_bytes(artifact)
    write_json(ROOT / 'baseline_manifest.json', {
        'data': 'training_data.csv',
        'data_sha256': file_digest(ROOT / 'training_data.csv'),
        'config': 'train_config.json',
        'config_sha256': file_digest(ROOT / 'train_config.json'),
        'code': SCRIPT.name,
        'code_sha256': file_digest(SCRIPT),
        'python_minor': python_minor(),
        'baseline_artifact': 'baseline_model.json',
        'baseline_artifact_sha256': digest(artifact),
    })
    print('INIT_OK')
    print('manifest_path=challenge_lab/baseline_manifest.json')


def change_data():
    expected = manifest()['data_sha256']
    if file_digest(ROOT / 'training_data.csv') != expected:
        raise ValueError('Data already differs from the recorded baseline')
    if digest(BASE_DATA) != expected:
        raise ValueError('This manifest does not identify the example baseline data')
    (ROOT / 'training_data.csv').write_bytes(CHANGED_DATA)
    print('DATA_CHANGED')


def restore_data():
    expected = manifest()['data_sha256']
    if expected != digest(BASE_DATA):
        raise ValueError('This manifest does not identify the example baseline data')
    if file_digest(ROOT / 'training_data.csv') != digest(CHANGED_DATA):
        raise ValueError('Current data is not the deliberate example change; do not overwrite it')
    (ROOT / 'training_data.csv').write_bytes(BASE_DATA)
    print('DATA_RESTORED')


def check():
    baseline = manifest()
    rebuilt = build()
    (ROOT / 'rebuilt_model.json').write_bytes(rebuilt)
    expected = {
        'data_sha256': baseline['data_sha256'],
        'config_sha256': baseline['config_sha256'],
        'code_sha256': baseline['code_sha256'],
        'python_minor': baseline['python_minor'],
        'baseline_artifact_file_sha256': baseline['baseline_artifact_sha256'],
        'artifact_sha256': baseline['baseline_artifact_sha256'],
    }
    observed = {
        'data_sha256': file_digest(ROOT / 'training_data.csv'),
        'config_sha256': file_digest(ROOT / 'train_config.json'),
        'code_sha256': file_digest(SCRIPT),
        'python_minor': python_minor(),
        'baseline_artifact_file_sha256': file_digest(ROOT / 'baseline_model.json'),
        'artifact_sha256': digest(rebuilt),
    }
    mismatches = [field for field in expected if expected[field] != observed[field]]
    input_matches = not any(field in mismatches for field in INPUT_FIELDS)
    artifact_matches = 'artifact_sha256' not in mismatches
    if not input_matches:
        status = 'INPUTS_CHANGED_BASELINE_COMPARISON_BLOCKED'
        reason = 'At least one recorded input, build condition, or baseline artifact file differs; this is not a like-for-like baseline rebuild.'
    elif not artifact_matches:
        status = 'INPUTS_MATCH_ARTIFACT_DIFFERENT'
        reason = 'Recorded inputs match, but the rebuilt artifact differs; investigate the build result.'
    else:
        status = 'MATCH'
        reason = 'Recorded inputs and rebuilt artifact match the baseline record.'
    report = {
        'status': status,
        'reason': reason,
        'input_matches': input_matches,
        'artifact_matches': artifact_matches,
        'mismatches': mismatches,
        'expected': expected,
        'observed': observed,
        'manifest_path': 'challenge_lab/baseline_manifest.json',
        'rebuilt_artifact_path': 'challenge_lab/rebuilt_model.json',
    }
    write_json(ROOT / 'check_report.json', report)
    if mismatches:
        evidence = ROOT / 'evidence'
        evidence.mkdir(exist_ok=True)
        first_failure = evidence / 'failed_comparison.json'
        if not first_failure.exists():
            (evidence / 'changed_training_data.csv').write_bytes((ROOT / 'training_data.csv').read_bytes())
            (evidence / 'changed_train_config.json').write_bytes((ROOT / 'train_config.json').read_bytes())
            (evidence / 'rebuilt_model.json').write_bytes(rebuilt)
            write_json(first_failure, report)
    print(f'status={status}')
    print(f'mismatches={mismatches}')
    print('report_path=challenge_lab/check_report.json')
    if mismatches:
        print('first_failed_report=challenge_lab/evidence/failed_comparison.json')


def main():
    commands = {'init': init, 'check': check, 'change-data': change_data, 'restore-data': restore_data}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print('Usage: python versioning_challenge.py init|check|change-data|restore-data')
        raise SystemExit(2)
    commands[sys.argv[1]]()


if __name__ == '__main__':
    main()


Verified course plan date: 2026-11-04