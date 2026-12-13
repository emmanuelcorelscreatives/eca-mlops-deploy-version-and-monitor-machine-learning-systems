MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 8: Run tracking
Resource: track_run.py
Purpose: Complete runnable example for recording run settings, evaluation metrics, and code and data identities.

from hashlib import sha256
from pathlib import Path

import mlflow
import sklearn
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from sklearn.model_selection import train_test_split

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("run-tracking-demo")

iris = load_iris()
code_file = Path(__file__)
data_file = Path(iris.filename)
code_sha256 = sha256(code_file.read_bytes()).hexdigest()
data_sha256 = sha256(data_file.read_bytes()).hexdigest()

X_train, X_test, y_train, y_test = train_test_split(
    iris.data,
    iris.target,
    test_size=0.2,
    random_state=42,
    stratify=iris.target,
)
model = LogisticRegression(C=1.0, max_iter=200, solver="lbfgs")

with mlflow.start_run(run_name="iris-logreg-baseline") as run:
    mlflow.log_params(
        {
            "C": model.C,
            "max_iter": model.max_iter,
            "solver": model.solver,
            "test_size": 0.2,
            "split_seed": 42,
            "stratified": True,
        }
    )
    mlflow.set_tags(
        {
            "code_file": code_file.name,
            "code_sha256": code_sha256,
            "data_source": "sklearn.datasets.load_iris",
            "data_source_file": data_file.name,
            "data_sha256": data_sha256,
            "sklearn_version": sklearn.__version__,
        }
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    test_accuracy = accuracy_score(y_test, predictions)
    test_balanced_accuracy = balanced_accuracy_score(y_test, predictions)
    mlflow.log_metrics(
        {
            "test_accuracy": test_accuracy,
            "test_balanced_accuracy": test_balanced_accuracy,
        }
    )

print(f"run_id={run.info.run_id}")
print(f"test_accuracy={test_accuracy}")
print(f"test_balanced_accuracy={test_balanced_accuracy}")

Verified course plan date: 2026-11-04