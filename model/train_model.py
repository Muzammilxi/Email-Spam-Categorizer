import pickle
import re
from pathlib import Path

import numpy as np
import pandas as pd
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.utils.class_weight import compute_class_weight

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "final_emails.csv"
MODEL_DIR = BASE_DIR / "model"
SPAM_MODEL_PATH = MODEL_DIR / "spam_model.h5"
CATEGORY_MODEL_PATH = MODEL_DIR / "category_model.pkl"
TOKENIZER_PATH = MODEL_DIR / "tokenizer.pkl"

VOCAB_SIZE = 20000
EMBED_INPUT_DIM = VOCAB_SIZE + 1
MAX_SEQUENCE_LEN = 200
HAM_CATEGORY_ORDER = ["Marketing", "Sports", "Finance", "Invitation", "Love", "General"]
SPAM_CATEGORY_ORDER = ["Phishing", "Lottery", "Scam", "Malware", "Adult", "Fake Job", "Crypto Scam"]
CATEGORY_ORDER = HAM_CATEGORY_ORDER + SPAM_CATEGORY_ORDER

SPAM_SUBCATEGORY_RULES = [
    ("Phishing", ["verify", "suspend", "account", "urgent", "identity", "login"]),
    ("Lottery", ["winner", "congratulations", "prize", "lucky", "selected", "claim"]),
    ("Fake Job", ["salary", "work from home", "hiring", "earn per day", "no experience"]),
    ("Crypto Scam", ["bitcoin", "crypto", "blockchain", "double your money", "invest now"]),
    ("Adult", ["dating", "singles", "adult", "hot", "meet tonight"]),
    ("Scam", ["inheritance", "transfer", "foreign", "million dollars", "next of kin"]),
    ("Malware", ["click here", "download", "link", "install", "free software"]),
]

_STOPWORDS = None
_LEMMATIZER = None


def _ensure_nltk():
    import nltk

    for pkg in ("punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"):
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass


def _ensure_nlp_resources():
    global _STOPWORDS, _LEMMATIZER
    _ensure_nltk()
    if _STOPWORDS is None:
        _STOPWORDS = set(stopwords.words("english"))
    if _LEMMATIZER is None:
        _LEMMATIZER = WordNetLemmatizer()


def preprocess_text(text: str) -> str:
    _ensure_nlp_resources()
    text = str(text).lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = word_tokenize(text)
    tokens = [_LEMMATIZER.lemmatize(tok) for tok in tokens if tok not in _STOPWORDS and len(tok) > 1]
    return " ".join(tokens)


def assign_spam_subcategory(text: str) -> str:
    raw = str(text).lower()
    for subcategory, keywords in SPAM_SUBCATEGORY_RULES:
        if any(keyword in raw for keyword in keywords):
            return subcategory
    # Deterministic default for unmatched spam text.
    return "Scam"


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset missing at {DATA_PATH}. Run data/download_data.py first.")
    df = pd.read_csv(DATA_PATH)
    required = {"text", "label", "category"}
    if not required.issubset(df.columns):
        raise ValueError("Dataset must include columns: text, label, category")
    df = df.dropna(subset=["text", "label", "category"]).copy()
    df["text"] = df["text"].astype(str)
    df["label"] = df["label"].astype(str).str.lower()
    df["category"] = df["category"].astype(str)
    # Upgrade spam rows from generic "Spam" into specific spam subcategories.
    spam_mask = df["label"] == "spam"
    df.loc[spam_mask, "category"] = df.loc[spam_mask, "text"].apply(assign_spam_subcategory)

    unknown = set(df["category"].unique()) - set(CATEGORY_ORDER)
    if unknown:
        raise ValueError(f"Unknown categories in data: {unknown}. Expected subset of {CATEGORY_ORDER}")
    df["processed_text"] = df["text"].apply(preprocess_text)
    df["label_bin"] = df["label"].map({"ham": 0, "spam": 1})
    if df["label_bin"].isna().any():
        raise ValueError("Labels must be ham or spam")
    return df


def _build_spam_model(input_dim: int):
    from tensorflow.keras.layers import (
        Bidirectional,
        Dense,
        Dropout,
        Embedding,
        Input,
        LSTM,
        SpatialDropout1D,
    )
    from tensorflow.keras.models import Model

    inp = Input(shape=(MAX_SEQUENCE_LEN,))
    x = Embedding(input_dim, 256)(inp)
    x = SpatialDropout1D(0.3)(x)
    x = Bidirectional(LSTM(128, return_sequences=True))(x)
    x = Bidirectional(LSTM(64))(x)
    x = Dense(64, activation="relu")(x)
    x = Dropout(0.4)(x)
    out = Dense(1, activation="sigmoid")(x)
    return Model(inputs=inp, outputs=out)


def _train_spam_model(model, x_train, y_train, x_val, y_val, epochs, class_weight, optimizer):
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

    model.compile(optimizer=optimizer, loss="binary_crossentropy", metrics=["accuracy"])
    cb = [
        EarlyStopping(
            monitor="val_loss",
            patience=3,
            min_delta=1e-3,
            restore_best_weights=True,
        ),
        ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2, min_delta=1e-4),
    ]
    model.fit(
        x_train,
        y_train,
        validation_data=(x_val, y_val),
        epochs=epochs,
        batch_size=64,
        class_weight=class_weight,
        callbacks=cb,
        verbose=1,
    )


def _spam_metrics(y_true, probs):
    y_pred = (probs.flatten() >= 0.5).astype(int)
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }


def _per_category_accuracy(y_true, y_pred, classes: list[str]) -> dict[str, float]:
    out = {}
    y_t = np.array(y_true)
    y_p = np.array(y_pred)
    for name in classes:
        mask = y_t == name
        if mask.sum() == 0:
            out[name] = 0.0
        else:
            out[name] = float((y_p[mask] == y_t[mask]).mean())
    return out


def _make_category_pipeline() -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(max_features=15000, ngram_range=(1, 2))),
            ("clf", LogisticRegression(max_iter=1000, C=1.0)),
        ]
    )


def train_category_model_tfidf(df: pd.DataFrame) -> Pipeline:
    """TF-IDF + Logistic Regression on full processed text; evaluate on a held-out split first."""
    X = df["processed_text"].astype(str)
    y = df["category"].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    pipeline = _make_category_pipeline()
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(
        f"Category model (TF-IDF + LR) hold-out accuracy: {acc:.4f} | "
        f"F1 (weighted): {f1_score(y_test, y_pred, average='weighted', zero_division=0):.4f}"
    )
    cmatrix = confusion_matrix(y_test, y_pred, labels=CATEGORY_ORDER)
    print("\nConfusion matrix (hold-out, rows=true, cols=pred):")
    print("Labels:", CATEGORY_ORDER)
    print(cmatrix)
    per_cat = _per_category_accuracy(y_test.values, y_pred, CATEGORY_ORDER)
    print("\nPer-category accuracy (hold-out):")
    for k, v in per_cat.items():
        print(f"  {k}: {v * 100:.2f}%")

    pipeline_full = _make_category_pipeline()
    pipeline_full.fit(X, y)
    with open(CATEGORY_MODEL_PATH, "wb") as f:
        pickle.dump(pipeline_full, f)
    print(f"\nSaved category pipeline (trained on full data, n={len(df)}) to {CATEGORY_MODEL_PATH}")
    return pipeline_full


def main(category_only: bool = False):
    import tensorflow as tf
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    from tensorflow.keras.preprocessing.text import Tokenizer

    tf.random.set_seed(42)
    np.random.seed(42)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    df = load_data()
    if category_only:
        print("\n========== CATEGORY (TF-IDF + Logistic Regression) ==========")
        train_category_model_tfidf(df)
        return

    x_raw = df["processed_text"].astype(str).tolist()
    y_spam = df["label_bin"].values.astype(np.int32)

    idx = np.arange(len(df))
    train_idx, test_idx = train_test_split(
        idx, test_size=0.2, random_state=42, stratify=df["label"].values
    )

    x_train = [x_raw[i] for i in train_idx]
    x_test = [x_raw[i] for i in test_idx]
    y_spam_train, y_spam_test = y_spam[train_idx], y_spam[test_idx]

    tokenizer = Tokenizer(num_words=VOCAB_SIZE, oov_token="<OOV>")
    tokenizer.fit_on_texts(x_train)

    def to_pad(xs):
        seq = tokenizer.texts_to_sequences(xs)
        return pad_sequences(seq, maxlen=MAX_SEQUENCE_LEN)

    x_train_pad = to_pad(x_train)
    x_test_pad = to_pad(x_test)
    input_dim = EMBED_INPUT_DIM

    spam_classes = np.unique(y_spam_train)
    spam_cw = compute_class_weight(class_weight="balanced", classes=spam_classes, y=y_spam_train)
    spam_class_weight = {int(c): float(spam_cw[i]) for i, c in enumerate(spam_classes)}

    adam = Adam(learning_rate=0.001)
    min_spam_acc = 0.95

    def run_spam_training(epochs: int):
        spam_model = _build_spam_model(input_dim)
        _train_spam_model(
            spam_model,
            x_train_pad,
            y_spam_train,
            x_test_pad,
            y_spam_test,
            epochs,
            spam_class_weight,
            adam,
        )
        spam_probs = spam_model.predict(x_test_pad, verbose=0)
        sm = _spam_metrics(y_spam_test, spam_probs)
        return spam_model, sm

    spam_model, sm = run_spam_training(20)
    if sm["accuracy"] < min_spam_acc:
        print("Spam accuracy target not met after 20 epochs; retraining for 30 epochs...")
        spam_model, sm = run_spam_training(30)

    if sm["accuracy"] < min_spam_acc:
        raise RuntimeError(f"Spam accuracy below threshold: {sm['accuracy']:.4f} < {min_spam_acc}")

    print("\n========== SPAM (LSTM) REPORT ==========")
    print(
        f"Accuracy: {sm['accuracy']:.4f} | Precision: {sm['precision']:.4f} | "
        f"Recall: {sm['recall']:.4f} | F1: {sm['f1']:.4f}"
    )

    spam_model.save(SPAM_MODEL_PATH)
    with open(TOKENIZER_PATH, "wb") as f:
        pickle.dump(tokenizer, f)
    print(f"Saved {SPAM_MODEL_PATH}, {TOKENIZER_PATH}")

    print("\n========== CATEGORY (TF-IDF + Logistic Regression) ==========")
    train_category_model_tfidf(df)

    old_h5 = MODEL_DIR / "category_model.h5"
    if old_h5.exists():
        try:
            old_h5.unlink()
            print(f"Removed legacy {old_h5}")
        except OSError:
            pass


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Train spam/ham and category models.")
    parser.add_argument(
        "--category-only",
        action="store_true",
        help="Retrain only the category model (category_model.pkl).",
    )
    args = parser.parse_args()
    main(category_only=args.category_only)
