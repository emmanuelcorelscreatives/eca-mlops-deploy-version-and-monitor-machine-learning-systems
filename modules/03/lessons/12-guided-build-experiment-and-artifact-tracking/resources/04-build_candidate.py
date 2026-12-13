MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 12: Guided build: Experiment and artifact tracking
Resource: build_candidate.py
Purpose: Complete local example that logs input and code provenance, packages a pipeline, registers a candidate, and checks its recorded references.

import hashlib
import json
import platform
from importlib import metadata
from pathlib import Path

import mlflow
import mlflow.artifacts
import mlflow.data
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from mlflow.models import get_model_info, infer_signature
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.pipeline import Pipeline


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


training_path = Path('training.csv')
evaluation_path = Path('evaluation.csv')
code_path = Path(__file__)
for path in (training_path, evaluation_path):
    if not path.is_file():
        raise FileNotFoundError(path)

training_sha = sha256_file(training_path)
evaluation_sha = sha256_file(evaluation_path)
code_sha = sha256_file(code_path)
training = pd.read_csv(training_path)
evaluation = pd.read_csv(evaluation_path)
feature_names = ['age', 'usage']
train_x, train_y = training[feature_names], training['label']
eval_x, eval_y = evaluation[feature_names], evaluation['label']

pipeline = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    ('estimator', LogisticRegression(max_iter=200, random_state=7)),
])
pipeline.fit(train_x, train_y)
eval_predictions = pipeline.predict(eval_x)
accuracy = float(accuracy_score(eval_y, eval_predictions))
signature = infer_signature(train_x, pipeline.predict(train_x))
packages = ['mlflow', 'scikit-learn', 'pandas', 'numpy', 'cloudpickle']
package_versions = {name: metadata.version(name) for name in packages}
requirements = [f'{name}=={version}' for name, version in package_versions.items()]
model_name = 'demo-risk-candidate'

mlflow.set_tracking_uri('sqlite:///mlflow.db')
mlflow.set_experiment('candidate-build')
client = MlflowClient()

with mlflow.start_run(run_name='candidate-build') as active_run:
    run_id = active_run.info.run_id
    mlflow.log_input(
        mlflow.data.from_pandas(
            training,
            source=training_path.resolve().as_uri(),
            targets='label',
            name='training_snapshot',
        ),
        context='training',
    )
    mlflow.log_input(
        mlflow.data.from_pandas(
            evaluation,
            source=evaluation_path.resolve().as_uri(),
            targets='label',
            name='evaluation_snapshot',
        ),
        context='evaluation',
    )
    mlflow.log_params({
        'training_sha256': training_sha,
        'evaluation_sha256': evaluation_sha,
        'code_sha256': code_sha,
        'imputer_strategy': 'median',
        'estimator': 'LogisticRegression',
        'max_iter': 200,
        'random_state': 7,
    })
    mlflow.log_metrics({
        'evaluation_accuracy': accuracy,
        'evaluation_rows': len(evaluation),
    })
    for path in (training_path, evaluation_path, code_path):
        mlflow.log_artifact(str(path), artifact_path='provenance')
    mlflow.log_dict(
        {'python': platform.python_version(), 'packages': package_versions},
        'provenance/build_environment.json',
    )

    model_info = mlflow.sklearn.log_model(
        sk_model=pipeline,
        name='baseline_pipeline',
        input_example=train_x.head(2),
        signature=signature,
        pip_requirements=requirements,
    )
    version = mlflow.register_model(
        model_uri=model_info.model_uri,
        name=model_name,
        tags={
            'lifecycle': 'candidate',
            'source_run_id': run_id,
            'source_model_id': model_info.model_id,
            'training_sha256': training_sha,
            'evaluation_sha256': evaluation_sha,
            'code_sha256': code_sha,
        },
    )
    registered_uri = f'models:/{model_name}/{version.version}'
    record = {
        'registered_name': model_name,
        'registered_version': str(version.version),
        'registered_uri': registered_uri,
        'run_id': run_id,
        'logged_model_id': model_info.model_id,
        'logged_model_uri': model_info.model_uri,
        'training_sha256': training_sha,
        'evaluation_sha256': evaluation_sha,
        'code_sha256': code_sha,
        'evaluation_metric': 'evaluation_accuracy',
        'evaluation_accuracy': accuracy,
        'evaluation_rows': len(evaluation),
        'build_environment_artifact': 'provenance/build_environment.json',
    }
    Path('candidate_record.json').write_text(
        json.dumps(record, indent=2) + '\n', encoding='utf-8'
    )
    mlflow.log_artifact('candidate_record.json', artifact_path='provenance')

# Read the stored objects back rather than checking only local variables.
stored_run = client.get_run(run_id)
stored_version = client.get_model_version(model_name, str(version.version))
assert stored_run.data.params['training_sha256'] == training_sha
assert stored_run.data.params['evaluation_sha256'] == evaluation_sha
assert stored_run.data.params['code_sha256'] == code_sha
assert stored_run.data.metrics['evaluation_accuracy'] == accuracy
assert stored_version.tags['lifecycle'] == 'candidate'
assert stored_version.tags['source_run_id'] == run_id
assert stored_version.tags['source_model_id'] == model_info.model_id
assert stored_version.tags['training_sha256'] == training_sha
assert stored_version.tags['evaluation_sha256'] == evaluation_sha
assert stored_version.tags['code_sha256'] == code_sha
assert len(stored_run.inputs.dataset_inputs) == 2

for filename, expected_sha in (
    ('training.csv', training_sha),
    ('evaluation.csv', evaluation_sha),
    ('build_candidate.py', code_sha),
):
    downloaded = client.download_artifacts(run_id, f'provenance/{filename}')
    assert sha256_file(downloaded) == expected_sha

registered_info = get_model_info(registered_uri)
assert registered_info.signature is not None
model_dir = Path(mlflow.artifacts.download_artifacts(artifact_uri=registered_uri))
packaged_requirements = (model_dir / 'requirements.txt').read_text(encoding='utf-8')
assert f"scikit-learn=={package_versions['scikit-learn']}" in packaged_requirements
loaded = mlflow.sklearn.load_model(registered_uri)
assert loaded.predict(eval_x).tolist() == eval_predictions.tolist()

print(f'run_id: {run_id}')
print(f'logged_model_id: {model_info.model_id}')
print(f'registered_model: {model_name}')
print(f'registered_version: {version.version}')
print(f'evaluation_accuracy: {accuracy}')
print('Verification passed; see candidate_record.json')


Verified course plan date: 2026-11-04