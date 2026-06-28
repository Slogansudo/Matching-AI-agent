import logging
from pathlib import Path

import joblib
import pandas as pd

from app.config import settings
from app.services.ml.train_model import FEATURE_COLUMNS, save_model, train

logger = logging.getLogger("matching_agent.ml")

_model = None


def _load_model():
    global _model
    if _model is not None:
        return _model

    model_path = Path(settings.ml_model_path)

    if not model_path.exists():
        logger.warning("ML model topilmadi (%s). Avtomatik o'qitish boshlandi...", model_path)
        pipeline = train(n_samples=10_000)
        save_model(pipeline, str(model_path))
        _model = pipeline
        return _model

    _model = joblib.load(model_path)
    logger.info("ML model yuklandi: %s", model_path)
    return _model


def predict_acceptance_probability(candidates: list[dict]) -> list[float]:
    if not candidates:
        return []

    model = _load_model()
    df = pd.DataFrame(candidates)[FEATURE_COLUMNS]
    probabilities = model.predict_proba(df)[:, 1]
    return probabilities.tolist()
