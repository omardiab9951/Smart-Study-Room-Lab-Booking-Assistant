import joblib
import numpy as np
import pandas as pd
import os

# Load Neural Network & preprocessing artifacts
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "demand_predictor.pkl")
DAY_ENC_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "day_encoder.pkl")
ROOM_ENC_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "room_type_encoder.pkl")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "feature_scaler.pkl")

model = joblib.load(MODEL_PATH)
le_day = joblib.load(DAY_ENC_PATH)
le_room = joblib.load(ROOM_ENC_PATH)
scaler = joblib.load(SCALER_PATH)

def predict_demand(day, hour, room_type, is_exam_week=0, historical_load=0.5):
    """
    Neural Network Predictor: Returns (prediction: 1=Busy/0=Quiet, confidence: 0.0-1.0)
    """
    # 1. Encode categorical inputs
    try:
        day_enc = le_day.transform([day])[0]
    except ValueError:
        day_enc = 0
        
    try:
        room_enc = le_room.transform([room_type])[0]
    except ValueError:
        room_enc = 0

    # 2. Prepare features in EXACT order used during training
    X = pd.DataFrame([[day_enc, hour, room_enc, int(is_exam_week), float(historical_load)]],
                     columns=["day_enc", "hour", "room_type_enc", "is_exam_week", "historical_load"])
    
    # 3. Apply same scaling
    X_scaled = scaler.transform(X)
    
    # 4. Run Neural Network prediction
    pred = model.predict(X_scaled)[0]
    conf = model.predict_proba(X_scaled)[0][1]  # Probability of class 1 (Busy)
    
    return int(pred), round(conf, 2)