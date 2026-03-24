import joblib
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

primary_model = joblib.load(os.path.join(BASE_DIR, "models/primary_model.pkl"))
fallback_lr = joblib.load(os.path.join(BASE_DIR, "models/fallback_lr.pkl"))
fallback_dt = joblib.load(os.path.join(BASE_DIR, "models/fallback_dt.pkl"))
scaler = joblib.load(os.path.join(BASE_DIR, "models/scaler.pkl"))