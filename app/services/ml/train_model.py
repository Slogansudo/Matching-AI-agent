import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import joblib
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.config import settings
from app.services.ml.dataset import generate_dataset

FEATURE_COLUMNS = [
    "distance_km",
    "same_region",
    "delay_minutes",
    "capacity_ratio",
    "volume_ratio",
    "tur_mos",
]
TARGET_COLUMN = "accepted"


def train(n_samples: int = 10_000) -> Pipeline:
    df = generate_dataset(n_samples=n_samples)

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = Pipeline(steps=[
        ("scaler", StandardScaler()),
        ("classifier", GradientBoostingClassifier(
            n_estimators=200,
            max_depth=4,
            learning_rate=0.08,
            subsample=0.85,
            random_state=42,
        )),
    ])
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_proba)

    print(f"Train hajmi: {len(X_train)}, Test hajmi: {len(X_test)}")
    print(f"Accuracy: {acc:.4f}")
    print(f"ROC-AUC:  {auc:.4f}")

    importances = pipeline.named_steps["classifier"].feature_importances_
    print("\nFeature ahamiyatlari:")
    for name, imp in sorted(zip(FEATURE_COLUMNS, importances), key=lambda x: -x[1]):
        print(f"  {name}: {imp:.4f}")

    return pipeline


def save_model(pipeline: Pipeline, path: str | None = None):
    path = path or settings.ml_model_path
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, out_path)
    print(f"\nModel saqlandi: {out_path.resolve()}")


if __name__ == "__main__":
    model = train()
    save_model(model)
