
import json
import os

import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "linear_regression_model.json"
)

# Memuat model Linear Regression
with open(MODEL_PATH, "r", encoding="utf-8") as file:
    model = json.load(file)

FEATURES = model["features"]
MEANS = np.array(model["means"], dtype=float)
STDS = np.array(model["stds"], dtype=float)
COEFFICIENTS = np.array(
    model["coefficients"],
    dtype=float
)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "API KostTrack berhasil dijalankan!",
        "model": model["model_name"],
        "algorithm": model["algorithm"]
    })


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Data JSON tidak valid."
        }), 400

    # Memeriksa kelengkapan fitur
    missing = [
        feature
        for feature in FEATURES
        if feature not in data
    ]

    if missing:
        return jsonify({
            "error": "Fitur belum lengkap.",
            "missing_features": missing
        }), 400

    # Mengubah input menjadi angka
    try:
        values = np.array(
            [float(data[feature]) for feature in FEATURES],
            dtype=float
        )
    except (TypeError, ValueError):
        return jsonify({
            "error": "Semua nilai fitur harus berupa angka."
        }), 400

    if not np.all(np.isfinite(values)):
        return jsonify({
            "error": "Nilai fitur tidak valid."
        }), 400

    # Memastikan ukuran parameter model sesuai
    if (
        len(MEANS) != len(FEATURES)
        or len(STDS) != len(FEATURES)
        or len(COEFFICIENTS) != len(FEATURES) + 1
    ):
        return jsonify({
            "error": "Struktur parameter model tidak sesuai."
        }), 500

    # Standardisasi input
    safe_stds = STDS.copy()
    safe_stds[safe_stds == 0] = 1

    scaled_values = (values - MEANS) / safe_stds

    # Perhitungan Linear Regression
    input_vector = np.insert(scaled_values, 0, 1)

    prediction = float(
        np.dot(input_vector, COEFFICIENTS)
    )

    return jsonify({
        "estimated_monthly_expenses": round(prediction, 2),
        "model": model["model_name"],
        "algorithm": model["algorithm"]
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
