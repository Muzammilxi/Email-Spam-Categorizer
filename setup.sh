#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="python"
if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
fi

if [ ! -d ".venv" ]; then
  "$PYTHON_BIN" -m venv .venv
fi

if [ -f ".venv/Scripts/activate" ]; then
  source .venv/Scripts/activate
else
  source .venv/bin/activate
fi

python -m pip install --upgrade pip
if ! pip install -r requirements.txt; then
  echo "Full requirements install failed (likely TensorFlow compatibility). Installing fallback stack..."
  pip install flask flask-sqlalchemy scikit-learn nltk numpy pandas requests
fi

python - <<'PY'
import nltk
for pkg in ["punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"]:
    try:
        nltk.download(pkg, quiet=True)
    except Exception:
        pass
print("NLTK resources ready.")
PY

python data/download_data.py
python model/train_model.py
python - <<'PY'
from app import app
from database.db import db
with app.app_context():
    db.create_all()
print("Database initialized.")
PY

echo "Starting server at http://localhost:5000"
python app.py
