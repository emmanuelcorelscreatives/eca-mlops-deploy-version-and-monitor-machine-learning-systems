MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 9: Model packaging
Resource: package_model.py
Purpose: Runnable example that packages fitted preprocessing and an estimator, reloads the inference artifact, and compares its predictions with the baseline path.

from pathlib import Path

import joblib
import numpy as np
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_iris(return_X_y=True, as_frame=True)
preprocessor = StandardScaler().fit(X)
estimator = LogisticRegression(max_iter=500).fit(preprocessor.transform(X), y)

sample = X.iloc[[0, 50, 100]]
baseline_predictions = estimator.predict(preprocessor.transform(sample))

pipeline = Pipeline([
    ("preprocess", preprocessor),
    ("estimator", estimator),
])

artifact_path = Path("candidate.joblib")
joblib.dump(pipeline, artifact_path)
loaded = joblib.load(artifact_path)
print("Packaged steps:", [(name, type(step).__name__) for name, step in loaded.steps])

packaged_predictions = loaded.predict(sample)
np.testing.assert_array_equal(packaged_predictions, baseline_predictions)
print("Baseline predictions:", baseline_predictions.tolist())
print("Packaged predictions:", packaged_predictions.tolist())
print("Baseline and packaged predictions match.")


Verified course plan date: 2026-11-04