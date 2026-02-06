# Risk ML Service

A Flask-based microservice for risk scoring using machine learning models. This service provides REST endpoints for health checks and fraud/risk predictions based on transaction features.

## Features

- **Model Loading**: Loads pre-trained scikit-learn models (`.joblib` format)
- **Health Check**: `/health` endpoint to verify service status and model availability
- **Risk Prediction**: `/predict` endpoint that accepts transaction features and returns risk scores

## Setup

### 1. Install Dependencies

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Model Path

By default, the service looks for the model at:
```
../PaymentIntegrationFramework/scripts/risk_model.joblib
```

You can override this with an environment variable:
```bash
export MODEL_PATH=/path/to/your/model.joblib
```

### 3. Run the Service

Activate the virtual environment and start the service:

```bash
source venv/bin/activate
MODEL_PATH=./risk_model.joblib PORT=5001 python app.py
```

## API Endpoints

### GET /health

Check service health and model status.

**Response:**
```json
{
  "status": "healthy",
  "model_path": "../PaymentIntegrationFramework/scripts/risk_model.joblib"
}
```

### POST /predict

Get risk score for transaction features.

**Request Body:**
```json
{
  "totalCount": 10,
  "failureCount": 3,
  "failureRate": 0.3,
  "countLast1Min": 5,
  "avgAmount": 100.50,
  "maxAmount": 500.00
}
```

**Response:**
```json
{
  "riskScore": 0.75,
  "prediction": 1,
  "probabilities": {
    "ok": 0.25,
    "fraud": 0.75
  }
}
```

- `riskScore`: Probability of fraud (0.0 to 1.0)
- `prediction`: Binary prediction (0 = OK, 1 = fraud)
- `probabilities`: Class probabilities

## Integration with Payment Framework

This service is designed to work with the Payment Integration Framework (Project 1) and Risk Detection System (Project 2). The Payment Framework can call this service's `/predict` endpoint with features from `TransactionWindowAggregator` to get ML-based risk scores.

## Development

### Project Structure

```
risk-ml-service/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── .gitignore         # Git ignore rules
```

### Testing

Test the health endpoint:
```bash
curl http://localhost:5001/health
```

Test the predict endpoint:
```bash
curl -X POST http://localhost:5001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "totalCount": 10,
    "failureCount": 5,
    "failureRate": 0.5,
    "countLast1Min": 3,
    "avgAmount": 200.0,
    "maxAmount": 1000.0
  }'
```


## Notes

- The service expects a scikit-learn model trained on 6 features: `totalCount`, `failureCount`, `failureRate`, `countLast1Min`, `avgAmount`, `maxAmount`
- Model should be saved using `joblib.dump()` and loaded with `joblib.load()`
- If no model is found, the service will still start but `/predict` will return a 503 error
