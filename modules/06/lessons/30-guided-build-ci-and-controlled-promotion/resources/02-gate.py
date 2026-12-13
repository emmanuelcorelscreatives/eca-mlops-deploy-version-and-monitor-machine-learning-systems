MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 30: Guided build: CI and controlled promotion
Resource: gate.py
Purpose: A concrete comparison gate that stops on a missing file, schema mismatch, hash mismatch, missing slice, or failed agreed metric rule.

Save as scripts/gate.py. Both evaluation reports must contain overall_accuracy as a number from 0 to 1 and slices as an object mapping the same slice names to accuracy numbers from 0 to 1. Each manifest must contain model_version; the candidate manifest must also contain model_sha256, dataset_id, and code_id. Candidate and contract input JSON must be identical.

import hashlib
import json
import os
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def accuracy(value, label):
    require(type(value) in (int, float) and 0 <= value <= 1,
            f'{label} must be a number between 0 and 1')
    return value


candidate = read('candidate/manifest.json')
baseline = read('baseline/manifest.json')
ce = read('candidate/evaluation.json')
be = read('baseline/evaluation.json')
for field in ('model_version', 'model_sha256', 'dataset_id', 'code_id'):
    require(isinstance(candidate.get(field), str) and bool(candidate[field]),
            f'candidate manifest missing {field}')
require(isinstance(baseline.get('model_version'), str) and bool(baseline['model_version']),
        'baseline manifest missing model_version')
require(read('candidate/input.json') == read('contracts/input.json'),
        'candidate input schema differs from serving contract')
actual_hash = hashlib.sha256(Path('candidate/model.joblib').read_bytes()).hexdigest()
require(actual_hash == candidate['model_sha256'], 'candidate model hash mismatch')
co = accuracy(ce.get('overall_accuracy'), 'candidate overall accuracy')
bo = accuracy(be.get('overall_accuracy'), 'baseline overall accuracy')
require(co >= bo, 'candidate overall accuracy is below baseline')
cs, bs = ce.get('slices'), be.get('slices')
require(isinstance(cs, dict) and isinstance(bs, dict) and bool(bs),
        'both reports need named slices')
require(cs.keys() == bs.keys(), 'candidate and baseline slice names differ')
comparison = {}
for name in sorted(bs):
    candidate_score = accuracy(cs[name], f'candidate slice {name}')
    baseline_score = accuracy(bs[name], f'baseline slice {name}')
    require(candidate_score >= baseline_score - 0.02,
            f'candidate slice {name} is more than 0.02 below baseline')
    comparison[name] = {'candidate': candidate_score, 'baseline': baseline_score}
report = {
    'passed': True,
    'commit': os.environ['GITHUB_SHA'],
    'candidate_version': candidate['model_version'],
    'baseline_version': baseline['model_version'],
    'model_sha256': actual_hash,
    'dataset_id': candidate['dataset_id'],
    'code_id': candidate['code_id'],
    'overall_accuracy': {'candidate': co, 'baseline': bo},
    'slice_accuracy': comparison,
    'rules': {'overall': 'candidate >= baseline',
              'each_slice': 'candidate >= baseline - 0.02'}
}
Path('gate.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, indent=2))

Verified course plan date: 2026-11-04