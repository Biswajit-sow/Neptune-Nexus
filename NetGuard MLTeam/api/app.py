# app.py  (single file: model_inference + API)

import os
import json
import pickle
import numpy as np
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
print(os.getcwd())

app = Flask(__name__)
CORS(app)


# ---------------------------
# 1) Model loading & inference
# ---------------------------

MODEL_DIR = "E:/Neptune-Nexus/NetGuard MLTeam/models"

def load_model():
    with open(os.path.join(MODEL_DIR, "isolation_forest_v2.pkl"), "rb") as f:
        model = pickle.load(f)
    with open(os.path.join(MODEL_DIR, "model_metadata.json"), "r") as f:
        metadata = json.load(f)
    return model, metadata

def predict_array(model, x_vec: np.ndarray):
    x_vec = np.asarray(x_vec).reshape(1, -1)
    score_arr = model.decision_function(x_vec)  # array of shape (1,)
    score = float(score_arr[0])                 # scalar
    anomaly_score = float(-score)
    is_anomaly = int(score < 0)
    return {
        "raw_score": score,
        "anomaly_score": anomaly_score,
        "is_anomaly": is_anomaly          # 1 = anomaly, 0 = normal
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
    try:
        data = request.get_json()
        
        # 1. Validate input exists
        if not data or "features" not in data:
            return jsonify({"error": "JSON body must contain 'features' list"}), 400
        
        # 2. Convert to numpy and validate dimensions
        features = np.array(data["features"], dtype=float)
        
        if features.shape[0] != EXPECTED_DIM:
            return jsonify({
                "error": "Dimension Mismatch",
                "message": f"The model expects {EXPECTED_DIM} features, but you sent {features.shape[0]}.",
                "received_length": features.shape[0]
            }), 400

        # 3. Perform prediction
        result = predict_array(model, features)
        
        # 4. Construct response
        response = {
            **result,
            "model_version": meta.get("version", "2.0"),
        }
        return jsonify(response)

    except Exception as e:
        # This catches any unexpected errors (like pickle version issues or math errors)
        # and sends the actual error message back to Postman.
        return jsonify({
            "error": "Internal Server Error",
            "message": str(e)
        }), 500

if __name__ == "__main__":
    # Set debug=True to see detailed logs in your terminal during development
    app.run(host="0.0.0.0", port=5000, debug=True)