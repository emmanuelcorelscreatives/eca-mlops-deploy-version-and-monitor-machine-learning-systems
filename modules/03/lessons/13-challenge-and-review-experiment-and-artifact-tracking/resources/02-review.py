MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 13: Challenge and review: Experiment and artifact tracking
Resource: review.py
Purpose: Read-only comparison of the example candidate, artifact, run inputs, code reference, and evaluation record.

import json
import sys

if len(sys.argv) != 2:
    raise SystemExit('Usage: python review.py candidate_review.json')

with open(sys.argv[1], encoding='utf-8') as file:
    record = json.load(file)

version = record['version']
artifact = record['artifact']
run = record['run']
evaluation = run['evaluation']

print(f"CANDIDATE: {version['name']} version {version['version']}")
issues = 0


def check(label, observed, expected):
    global issues
    if observed in (None, ''):
        print(f'ISSUE {label}: missing; expected {expected!r}')
        issues += 1
    elif observed != expected:
        print(f'ISSUE {label}: {observed!r}; expected {expected!r}')
        issues += 1
    else:
        print(f'CHECK {label}: OK')


check('version run', version.get('run_id'), run.get('run_id'))
check('artifact run', artifact.get('run_id'), run.get('run_id'))
check('artifact source', version.get('source'), artifact.get('source'))
check('training context', run['inputs'].get('context'), 'training')
check('training dataset digest', version['tags'].get('training_dataset_digest'), run['inputs'].get('training_dataset_digest'))
check('code commit', version['tags'].get('code_commit'), run['tags'].get('code_commit'))
check('evaluation run', evaluation.get('run_id'), run.get('run_id'))
check('evaluation split', evaluation.get('split'), 'validation')
check('evaluation metric', evaluation.get('metric'), 'validation_f1')
check('run metric versus evaluation', run['metrics'].get('validation_f1'), evaluation.get('value'))
check('validation score', version['tags'].get('validation_f1'), str(evaluation.get('value')))

if issues:
    print(f'RESULT: BLOCKED ({issues} issues)')
    raise SystemExit(1)
print('RESULT: CONSISTENT')


Verified course plan date: 2026-11-04