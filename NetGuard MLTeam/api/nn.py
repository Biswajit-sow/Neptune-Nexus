# app.py  (single file: model_inference + API)

import os
import json
import pickle
import numpy as np
from flask import Flask, request, jsonify
import os
print(os.getcwd())

# ---------------------------
# 1) Model loading & inference
# ---------------------------

MODEL_DIR = "E:/NetGuard ML/models"

def load_model():
    with open(os.path.join(MODEL_DIR, "isolation_forest_v2.pkl"), "rb") as f:
        model = pickle.load(f)
    with open(os.path.join(MODEL_DIR, "model_metadata.json"), "r") as f:
        metadata = json.load(f)
    return model, metadata

def predict_array(model, x_vec: np.ndarray):
    x_vec = np.asarray(x_vec).reshape(1, -1)
    score = model.decision_function(x_vec)  # >0 normal, <0 anomaly
    anomaly_score = -score
    is_anomaly = int(score < 0)                    # higher = more anomalous
    return {
        "raw_score": float(score),
        "anomaly_score": float(anomaly_score),
        "is_anomaly": int(score < 0)            # 1 = anomaly, 0 = normal
    }

def predict_batch(model, X: np.ndarray):
    X = np.asarray(X)
    scores = model.decision_function(X)
    anomaly_scores = -scores
    preds = (scores < 0).astype(int)
    return preds, anomaly_scores

# ---------------------------
# 2) Flask API
# ---------------------------

app = Flask(__name__)
model, meta = load_model()   # load once at startup
EXPECTED_DIM = meta["n_features"]

@app.route("/predict", methods=["POST"])
def predict():
    """
    Expects JSON:
    {
      "features": [v1, v2, ..., v65]  # already preprocessed vector
    }
    """
    data = request.get_json()
    print("RAW DATA FROM CLIENT:", data) 
    if not data or "features" not in data:
        return jsonify({"error": "JSON body must contain 'features' list"}), 400
    features = np.array(data["features"], dtype=float)
    print("FEATURES SHAPE:", features.shape)  
    if features.shape[0] != EXPECTED_DIM:
        return jsonify({
            "error": f"Expected feature vector of length {EXPECTED_DIM}, "
                     f"got {features.shape[0]}"
        }), 400 
    print("Received features length:", features.shape)

    result = predict_array(model, features)
    response = {
        **result,
        "model_version": meta.get("version", "2.0"),
    }
    return jsonify(response)

if __name__ == "__main__":
    # Run on localhost:5000 for frontend to consume
    app.run(host="0.0.0.0", port=5000, debug=False)
