from flask import Flask, request, jsonify
import joblib
import os

app = Flask(__name__)

MODEL_PATH = os.getenv("MODEL_PATH", "../PaymentIntegrationFramework/scripts/risk_model.joblib")
model = None

try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print(f"✓ Model loaded from {MODEL_PATH}")
except Exception as e:
    print(f"✗ Model not loaded: {e}")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy" if model is not None else "model_not_loaded",
        "model_path": MODEL_PATH
    })

@app.route("/predict", methods=["POST"])
def predict():
    if model is None:
        return jsonify({"error": "Model not loaded"}), 503
        
    try:
        data = request.json
        features = [[
            data.get("totalCount", 0),
            data.get("failureCount", 0),
            data.get("failureRate", 0.0),
            data.get("countLast1Min", 0),
            data.get("avgAmount", 0.0),
            data.get("maxAmount", 0.0)
        ]]
        
        proba = model.predict_proba(features)[0]
        fraud_probability = proba[1]
        prediction = model.predict(features)[0]
        
        return jsonify({
            "riskScore": float(fraud_probability),
            "prediction": int(prediction),
            "probabilities": {
                "ok": float(proba[0]),
                "fraud": float(proba[1])
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
