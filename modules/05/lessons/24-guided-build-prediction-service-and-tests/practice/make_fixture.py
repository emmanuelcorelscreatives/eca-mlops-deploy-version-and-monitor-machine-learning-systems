from pathlib import Path

import joblib
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Small demonstration fixture. The service never runs this file at startup.
examples = [
    {"age": 22, "monthly_spend": 20.0},
    {"age": 27, "monthly_spend": 30.0},
    {"age": 35, "monthly_spend": 80.0},
    {"age": 40, "monthly_spend": 90.0},
    {"age": 55, "monthly_spend": 150.0},
    {"age": 65, "monthly_spend": 180.0},
]
labels = [1, 1, 1, 0, 0, 0]
model = Pipeline([
    ("features", DictVectorizer(sparse=False)),
    ("classifier", LogisticRegression(max_iter=200)),
])
model.fit(examples, labels)
Path("artifacts").mkdir(exist_ok=True)
joblib.dump(model, "artifacts/model.joblib")
print("Wrote artifacts/model.joblib")
