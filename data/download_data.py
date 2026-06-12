import io
import random
import re
import zipfile
from pathlib import Path

import pandas as pd
import requests

DATA_URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
LEGACY_DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"
BASE_DIR = Path(__file__).resolve().parent.parent
SYNTHETIC_PATH = BASE_DIR / "data" / "synthetic_emails.csv"
FINAL_PATH = BASE_DIR / "data" / "final_emails.csv"
LOCAL_EMAILS_CSV = BASE_DIR / "data" / "emails.csv"

CATEGORY_KEYWORDS = {
    "Marketing": [
        "offer", "discount", "sale", "buy", "free", "deal", "promo", "win", "prize", "cash", "earn", "click",
        "subscribe", "unsubscribe", "limited time", "act now", "congratulations", "winner", "selected",
    ],
    "Finance": [
        "bank", "money", "payment", "invoice", "account", "transaction", "price", "loan", "credit", "debit",
        "fund", "transfer", "insurance", "tax", "salary", "budget", "investment", "stock",
    ],
    "Sports": [
        "game", "match", "score", "team", "player", "football", "cricket", "basketball", "tournament", "league",
        "championship", "stadium", "coach", "athlete", "fifa", "ipl",
    ],
    "Invitation": [
        "invite", "join", "event", "meeting", "party", "welcome", "rsvp", "attend", "ceremony", "webinar",
        "conference", "seminar", "register", "session", "workshop", "gathering",
    ],
    "Love": [
        "love", "miss", "dear", "heart", "care", "feel", "relationship", "darling", "together", "romantic",
        "affection", "kiss", "hug", "emotion",
    ],
}


def categorize_ham(text: str) -> str:
    lowered = text.lower()
    scores = {}
    for category, kws in CATEGORY_KEYWORDS.items():
        score = 0
        for kw in kws:
            if " " in kw:
                if kw in lowered:
                    score += 2
            else:
                score += len(re.findall(rf"\b{re.escape(kw)}\b", lowered))
        scores[category] = score
    best = max(scores, key=scores.get)
    if scores[best] > 0:
        return best
    return "General"


def generate_synthetic_dataset(n_rows: int = 2000) -> pd.DataFrame:
    random.seed(42)
    templates = {
        "Spam": [
            "Win a free prize now, limited deal only for you!",
            "Exclusive offer! Buy now and get huge discount.",
            "You have won cash reward, claim immediately.",
            "Promo alert! Free voucher waiting for your response.",
        ],
        "Sports": [
            "The football match starts at 7 pm, join the team.",
            "Great game today, player scored the winning goal.",
            "Cricket score update: your team is leading.",
            "Practice session for the match is tomorrow evening.",
        ],
        "Finance": [
            "Your bank account statement is ready for review.",
            "Invoice payment reminder for this month.",
            "Transaction completed, check account balance now.",
            "Price update on your subscribed finance report.",
        ],
        "Marketing": [
            "Special sale offer with discount on all products.",
            "Buy one get one free deal ends tonight.",
            "Limited promo campaign starts this weekend.",
            "New launch offer available for early customers.",
        ],
        "Invitation": [
            "You are invited to the team meeting tomorrow.",
            "Join us for the event this Friday night.",
            "Party invite: please RSVP before Monday.",
            "Welcome to our community event next week.",
        ],
        "Love": [
            "Dear friend, I miss you and care deeply.",
            "Love and warm heart wishes for your day.",
            "I feel grateful for our relationship and trust.",
            "Thinking of you with love and care always.",
        ],
        "General": [
            "Please remember to submit your assignment by noon.",
            "Let's catch up after lunch regarding the update.",
            "I will call you once I reach home.",
            "Thanks for your message, noted and acknowledged.",
        ],
    }

    classes = list(templates.keys())
    rows = []
    for _ in range(n_rows):
        category = random.choice(classes)
        text = random.choice(templates[category])
        label = "spam" if category == "Spam" else "ham"
        rows.append({"text": text, "label": label, "category": category})
    return pd.DataFrame(rows)


def parse_uci_dataset(raw_text: str) -> pd.DataFrame:
    rows = []
    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        label, text = parts
        label = label.strip().lower()
        text = text.strip()
        if label not in {"spam", "ham"}:
            continue
        category = "Spam" if label == "spam" else categorize_ham(text)
        rows.append({"text": text, "label": label, "category": category})
    return pd.DataFrame(rows)


def _read_spam_collection_zip(content: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        names = archive.namelist()
        target = None
        for n in names:
            if n.endswith("SMSSpamCollection") and not n.endswith("/"):
                target = n
                break
        if target is None:
            raise FileNotFoundError("SMSSpamCollection not found in zip: " + repr(names[:5]))
        with archive.open(target) as file_obj:
            return file_obj.read().decode("utf-8", errors="ignore")


def download_and_prepare() -> pd.DataFrame:
    last_err: Exception | None = None
    for url in (DATA_URL, LEGACY_DATA_URL):
        try:
            response = requests.get(url, timeout=45)
            response.raise_for_status()
            raw_data = _read_spam_collection_zip(response.content)
            df = parse_uci_dataset(raw_data)
            if df.empty:
                raise ValueError("Parsed UCI dataset is empty.")
            print(f"Loaded UCI SMS Spam Collection from {url} ({len(df)} messages)")
            return df
        except Exception as exc:
            last_err = exc
            continue
    if LOCAL_EMAILS_CSV.exists():
        try:
            local_df = pd.read_csv(LOCAL_EMAILS_CSV)
            if {"text", "label", "category"}.issubset(local_df.columns) and not local_df.empty:
                print(f"Using local dataset {LOCAL_EMAILS_CSV} ({len(local_df)} rows) after download failure: {last_err}")
                return local_df.dropna(subset=["text", "label", "category"]).copy()
        except Exception as exc:
            last_err = exc
    print(f"Falling back to generated placeholder rows due to: {last_err}")
    return generate_synthetic_dataset(2000)


def main() -> None:
    FINAL_PATH.parent.mkdir(parents=True, exist_ok=True)
    base_df = download_and_prepare()
    if not SYNTHETIC_PATH.exists():
        raise FileNotFoundError(
            f"Synthetic dataset not found at {SYNTHETIC_PATH}. Run data/generate_synthetic_data.py first."
        )
    synthetic_df = pd.read_csv(SYNTHETIC_PATH)
    required = {"text", "label", "category"}
    if not required.issubset(set(synthetic_df.columns)):
        raise ValueError(f"synthetic_emails.csv must have columns: {required}")
    synthetic_df = synthetic_df.dropna(subset=["text", "label", "category"]).copy()

    merged = pd.concat([base_df, synthetic_df], ignore_index=True)
    merged = merged.dropna(subset=["text", "label", "category"]).reset_index(drop=True)
    merged = merged.sample(frac=1, random_state=42).reset_index(drop=True)
    merged.to_csv(FINAL_PATH, index=False)

    print(f"Saved merged dataset to {FINAL_PATH} with {len(merged)} rows")
    print("Label counts:", merged["label"].value_counts().to_dict())
    print("Category counts:", merged["category"].value_counts().to_dict())


if __name__ == "__main__":
    main()
