MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 10: Artifact signatures
Resource: artifact_signature_demo.py
Purpose: Run a self-contained artifact-signature and recorded-dependency check in the pinned course Python environment.

from importlib.metadata import version
from pathlib import Path
from platform import python_version

import mlflow.models
import mlflow.pyfunc
import mlflow.sklearn
import pandas as pd
import yaml
from mlflow.exceptions import MlflowException
from mlflow.models import infer_signature
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

artifact = Path('iris_signed')
if artifact.exists():
    raise SystemExit('iris_signed already exists; inspect or move it before another run')

iris = load_iris(as_frame=True)
features = iris.data
model = Pipeline([
    ('scale', StandardScaler()),
    ('classifier', LogisticRegression(max_iter=300)),
])
model.fit(features, iris.target)

input_example = features.iloc[[0]].copy()
signature = infer_signature(input_example, model.predict(input_example))
mlflow.sklearn.save_model(
    sk_model=model,
    path=str(artifact),
    signature=signature,
    input_example=input_example,
)

info = mlflow.models.get_model_info(str(artifact))
assert info.signature is not None and info.signature.inputs is not None
print('INPUT SIGNATURE:', info.signature.inputs)
print('OUTPUT SIGNATURE:', info.signature.outputs)

mlflow.models.validate_schema(input_example, info.signature.inputs)
loaded = mlflow.pyfunc.load_model(str(artifact))
print('COMPATIBLE PREDICTION:', loaded.predict(input_example))

incompatible = input_example.drop(columns=['petal width (cm)'])
try:
    loaded.predict(incompatible)
except MlflowException as exc:
    assert 'petal width (cm)' in str(exc), str(exc)
    print('INCOMPATIBLE:', str(exc).splitlines()[0])
else:
    raise AssertionError('A missing required column was not rejected')

recorded_python = yaml.safe_load((artifact / 'python_env.yaml').read_text())['python']
actual_python = python_version()
print('PYTHON:', 'recorded', recorded_python, 'installed', actual_python)
assert recorded_python == actual_python

requirements = (artifact / 'requirements.txt').read_text().splitlines()
seen = set()
for line in requirements:
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    if line.startswith('-'):
        raise RuntimeError(f'Inspect referenced requirement or option: {line}')
    requirement = Requirement(line)
    if requirement.marker and not requirement.marker.evaluate():
        continue
    if not str(requirement.specifier):
        raise RuntimeError(f'Requirement is not version-constrained: {line}')
    installed = version(requirement.name)
    if installed not in requirement.specifier:
        raise RuntimeError(f'{line} does not match installed {installed}')
    seen.add(canonicalize_name(requirement.name))
    print('PACKAGE MATCH:', requirement.name, installed)
assert 'scikit-learn' in seen, 'scikit-learn is absent from recorded requirements'
print('Recorded requirements match this environment.')

Run once with: python artifact_signature_demo.py
The script intentionally stops rather than overwriting an existing iris_signed directory.

Verified course plan date: 2026-11-04