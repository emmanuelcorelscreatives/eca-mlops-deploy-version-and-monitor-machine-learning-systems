MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 30: Guided build: CI and controlled promotion
Resource: promote.py
Purpose: A staging identity check and decision-record writer that uses the workflow run’s actual environment review.

Save as scripts/promote.py. The reviewer must enter a reason in the GitHub environment approval comment. This script does not load or execute the model file.

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


root = Path('staging-package')
def read(name):
    return json.loads((root / name).read_text(encoding='utf-8'))

def require(condition, message):
    if not condition:
        raise SystemExit(message)

manifest = read('manifest.json')
gate = read('gate.json')
reviews = read('reviews.json')
require(isinstance(reviews, list), 'review history is not a list')
approvals = [r for r in reviews
             if r.get('state') == 'approved'
             and any(e.get('name') == 'staging' for e in r.get('environments', []))
             and isinstance(r.get('comment'), str) and r['comment'].strip()
             and isinstance(r.get('user'), dict) and r['user'].get('login')]
require(approvals, 'staging approval with an approver and reason is required')
require(gate.get('passed') is True, 'missing passing gate')
require(gate.get('commit') == os.environ['GITHUB_SHA'], 'gate commit differs from run')
require(gate.get('candidate_version') == manifest.get('model_version'),
        'candidate version differs from gate')
model_hash = hashlib.sha256((root / 'model.joblib').read_bytes()).hexdigest()
require(model_hash == manifest.get('model_sha256') == gate.get('model_sha256'),
        'downloaded model differs from checked candidate')
require(read('input.json') == read('contract.json'), 'packaged schema mismatch')
review = approvals[-1]
decision = {
    'environment': 'staging',
    'decision': 'approved',
    'model_version': manifest['model_version'],
    'model_sha256': model_hash,
    'commit': os.environ['GITHUB_SHA'],
    'run_id': os.environ['GITHUB_RUN_ID'],
    'approved_by': review['user']['login'],
    'rationale': review['comment'].strip(),
    'recorded_at_utc': datetime.now(timezone.utc).isoformat()
}
(root / 'decision.json').write_text(json.dumps(decision, indent=2) + '\n', encoding='utf-8')
print(json.dumps(decision, indent=2))

Verified course plan date: 2026-11-04