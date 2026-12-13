MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 13: Challenge and review: Experiment and artifact tracking
Resource: inspect_mlflow.py
Purpose: Read a student's existing MLflow model version and linked run without changing either record.

import sys
from mlflow import MlflowClient

if len(sys.argv) != 3:
    raise SystemExit('Usage: python inspect_mlflow.py MODEL_NAME VERSION')

name, version_number = sys.argv[1:]
client = MlflowClient()
version = client.get_model_version(name, version_number)
print('MODEL:', version.name)
print('VERSION:', version.version)
print('SOURCE:', version.source)
print('RUN ID:', version.run_id or '(not recorded)')
print('VERSION TAGS:', dict(version.tags or {}))

if not version.run_id:
    raise SystemExit('BLOCKED: no linked run ID to inspect')

run = client.get_run(version.run_id)
print('LINKED RUN:', run.info.run_id)
print('RUN CODE TAG:', run.data.tags.get('code_commit', '(not recorded)'))
print('RUN METRICS:', dict(run.data.metrics))

inputs = run.inputs.dataset_inputs if run.inputs else []
if not inputs:
    print('DATASET INPUTS: (not recorded)')
for entry in inputs:
    dataset = entry.dataset
    contexts = [tag.value for tag in entry.tags if tag.key == 'mlflow.data.context']
    print('DATASET NAME:', dataset.name)
    print('DATASET DIGEST:', dataset.digest)
    print('DATASET CONTEXT:', contexts or '(not recorded)')

print('RUN ARTIFACT URI:', run.info.artifact_uri)


Verified course plan date: 2026-11-04