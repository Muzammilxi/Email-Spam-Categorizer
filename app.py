import os
import sys
from collections import Counter

from flask import Flask, jsonify, render_template, request

from database.db import Prediction, db, init_db
from model.predict import predict_email

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "email_predictions.db")

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
init_db(app)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict_route():
    payload = request.get_json(silent=True) or {}
    text = (payload.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Email text is required."}), 400

    try:
        result = predict_email(text)
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 500
    except Exception as exc:
        return jsonify({"error": f"Prediction failed: {exc}"}), 500

    entry = Prediction(
        email_text=text,
        spam_ham_result=result["spam_ham"],
        category=result["category"],
        confidence=float(result["confidence"]),
    )
    db.session.add(entry)
    db.session.commit()

    result["id"] = entry.id
    return jsonify(result)


@app.route("/feedback", methods=["POST"])
def feedback():
    payload = request.get_json(silent=True) or {}
    prediction_id = payload.get("id")
    correct_label = payload.get("correct_label")
    correct_category = payload.get("correct_category")

    if not prediction_id:
        return jsonify({"error": "Prediction id is required."}), 400
    record = Prediction.query.get(prediction_id)
    if not record:
        return jsonify({"error": "Prediction record not found."}), 404

    if correct_label and correct_category:
        record.user_feedback = f"{correct_label}|{correct_category}"
    elif correct_label:
        record.user_feedback = str(correct_label)
    elif correct_category:
        record.user_feedback = str(correct_category)
    else:
        record.user_feedback = "confirmed"

    db.session.commit()
    return jsonify({"message": "Feedback saved successfully."})


@app.route("/history")
def history():
    records = Prediction.query.order_by(Prediction.timestamp.desc()).limit(50).all()
    return render_template("history.html", predictions=records)


@app.route("/history/clear", methods=["POST"])
def clear_history():
    deleted = Prediction.query.delete()
    db.session.commit()
    return jsonify({"message": "History cleared successfully.", "deleted": deleted})


def calculate_stats():
    records = Prediction.query.all()
    total = len(records)
    spam_count = sum(1 for r in records if r.spam_ham_result == "Spam")
    ham_count = total - spam_count
    spam_pct = round((spam_count / total) * 100, 2) if total else 0.0

    corrections = 0
    confirmations = 0
    for r in records:
        if not r.user_feedback:
            continue
        if r.user_feedback == "confirmed":
            confirmations += 1
        else:
            corrections += 1

    feedback_total = corrections + confirmations
    accuracy_est = round((confirmations / feedback_total) * 100, 2) if feedback_total else 0.0
    category_counts = Counter(r.category for r in records)

    return {
        "total_predictions": total,
        "spam_count": spam_count,
        "ham_count": ham_count,
        "spam_percentage": spam_pct,
        "feedback_corrections": corrections,
        "feedback_confirmations": confirmations,
        "accuracy_estimate": accuracy_est,
        "category_breakdown": dict(category_counts),
    }


@app.route("/stats")
def stats():
    return render_template("stats.html", stats=calculate_stats())


@app.route("/api/stats")
def api_stats():
    return jsonify(calculate_stats())


def run_test():
    with app.test_client() as client:
        response = client.post(
            "/predict",
            json={"text": "Congratulations! You have won a free deal. Claim your offer now."},
        )
        print("Status:", response.status_code)
        print("Response:", response.get_json())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        run_test()
    else:
        app.run(host="0.0.0.0", port=5000, debug=False)
