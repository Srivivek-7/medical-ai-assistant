from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
import os
import sys

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")

# Load datasets from a single data directory (deterministic)
def read_csv_from_data(name):
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        print(f"ERROR: {path} not found", file=sys.stderr)
        return pd.DataFrame()
    try:
        df = pd.read_csv(path)
        print(f"Loaded {name} from {path}")
        return df
    except Exception as e:
        print(f"ERROR reading {path}: {e}", file=sys.stderr)
        return pd.DataFrame()

diseases = read_csv_from_data("diseases.csv")
medicines = read_csv_from_data("medicines.csv")
remedies = read_csv_from_data("remedies.csv")

EMERGENCY_LEVEL = "High"


@app.route("/predict", methods=["POST"])
def predict():
    print(f"Incoming request from {request.remote_addr}: method={request.method}")
    print("Headers:")
    for k, v in request.headers.items():
        print(f"  {k}: {v}")
    try:
        user_input = request.json.get("symptom", "").lower()
    except Exception as e:
        print("Invalid JSON payload:", e)
        return jsonify({"error": "Invalid JSON payload"}), 400

    if diseases.empty:
        return jsonify({"error": "Disease database not available"}), 500

    # normalized keyword scoring
    best_score = 0.0
    best_row = None

    for _, row in diseases.iterrows():
        keywords_cell = row.get("keywords", "")
        keywords = [k.strip().lower() for k in str(keywords_cell).split("|") if k.strip()]
        if not keywords:
            keywords = [tok for tok in str(row.get("disease", "")).lower().split() if tok]

        match_count = 0
        for kw in keywords:
            if kw and kw in user_input:
                match_count += 1

        # include exact disease name match as strong signal
        disease_name = str(row.get("disease", "")).lower()
        if disease_name and disease_name in user_input:
            match_count += 1

        norm_score = match_count / max(1, len(keywords))
        if norm_score > best_score:
            best_score = norm_score
            best_row = row

    # threshold for confident match
    if best_row is not None and best_score >= 0.2:
        disease_name = best_row.get("disease")
        med_list = medicines[medicines.get("disease") == disease_name]["medicine"].tolist() if not medicines.empty else []
        remedy_list = remedies[remedies.get("disease") == disease_name]["remedy"].tolist() if not remedies.empty else []

        return jsonify({
            "disease": disease_name,
            "doctor": best_row.get("doctor", "General Physician"),
            "severity": best_row.get("severity", "Unknown"),
            "medicines": med_list,
            "remedies": remedy_list,
            "emergency": str(best_row.get("severity", "")).lower() == EMERGENCY_LEVEL.lower(),
            "score": best_score
        })

    return jsonify({
        "disease": "Unknown",
        "doctor": "General Physician",
        "severity": "Unknown",
        "medicines": [],
        "remedies": [],
        "emergency": False
    })


@app.route("/", methods=["GET"])
def health():
    # serve frontend index if available
    try:
        return render_template('index.html')
    except Exception:
        return jsonify({"status":"ok"})


if __name__ == "__main__":
    # ensure pandas is available and datasets loaded
    app.run(host="127.0.0.1", port=5001, debug=True)
