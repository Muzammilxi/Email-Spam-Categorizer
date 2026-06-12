import pickle
from pathlib import Path
from typing import Any, Dict

import numpy as np

from model.train_model import MAX_SEQUENCE_LEN, preprocess_text

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"
SPAM_MODEL_PATH = MODEL_DIR / "spam_model.h5"
CATEGORY_MODEL_PATH = MODEL_DIR / "category_model.pkl"
TOKENIZER_PATH = MODEL_DIR / "tokenizer.pkl"

_MODEL_CACHE: Dict[str, Any] = {}
HAM_CATEGORIES = {"Marketing", "Sports", "Finance", "Invitation", "Love", "General"}
SPAM_CATEGORIES = {"Phishing", "Lottery", "Scam", "Malware", "Adult", "Fake Job", "Crypto Scam"}


def _load_artifacts() -> None:
    if _MODEL_CACHE.get("loaded"):
        return
    if not all(p.exists() for p in (SPAM_MODEL_PATH, CATEGORY_MODEL_PATH, TOKENIZER_PATH)):
        raise FileNotFoundError(
            "Trained models missing. Run model/train_model.py after data/download_data.py."
        )
    from tensorflow.keras.models import load_model

    with open(TOKENIZER_PATH, "rb") as f:
        tokenizer = pickle.load(f)
    with open(CATEGORY_MODEL_PATH, "rb") as f:
        category_pipeline = pickle.load(f)
    spam_model = load_model(SPAM_MODEL_PATH)
    _MODEL_CACHE.update(
        {
            "loaded": True,
            "spam_model": spam_model,
            "category_pipeline": category_pipeline,
            "tokenizer": tokenizer,
        }
    )


def predict_email(text: str) -> Dict[str, object]:
    _load_artifacts()
    from tensorflow.keras.preprocessing.sequence import pad_sequences

    cleaned = preprocess_text(text) or "empty"
    tokenizer = _MODEL_CACHE["tokenizer"]
    spam_model = _MODEL_CACHE["spam_model"]
    category_pipeline = _MODEL_CACHE["category_pipeline"]

    seq = tokenizer.texts_to_sequences([cleaned])
    padded = pad_sequences(seq, maxlen=MAX_SEQUENCE_LEN)

    spam_prob = float(spam_model.predict(padded, verbose=0)[0][0])
    category = str(category_pipeline.predict([cleaned])[0])
    cat_probs = category_pipeline.predict_proba([cleaned])[0]
    cat_conf = float(np.max(cat_probs))

    if spam_prob >= 0.5:
        spam_ham = "Spam"
        bin_conf = spam_prob
    else:
        spam_ham = "Ham"
        bin_conf = 1.0 - spam_prob

    if spam_ham == "Spam":
        subtype = category if category in SPAM_CATEGORIES else "Scam"
    else:
        subtype = category if category in HAM_CATEGORIES else "General"

    confidence = round(max(bin_conf, cat_conf) * 100.0, 2)

    return {
        "spam_ham": spam_ham,
        "category": subtype,
        "subcategory": subtype,
        "confidence": confidence,
    }
