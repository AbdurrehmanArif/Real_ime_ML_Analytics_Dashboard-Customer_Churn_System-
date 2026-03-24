import pandas as pd
from app.model_loder import primary_model, fallback_lr, fallback_dt, scaler


EXPECTED_COLUMNS = None 


def preprocess_input(data_dict):

    df = pd.DataFrame([data_dict])

  
    df = pd.get_dummies(df)

    global EXPECTED_COLUMNS

    
    if EXPECTED_COLUMNS is None:
        EXPECTED_COLUMNS = df.columns

   
    df = df.reindex(columns=EXPECTED_COLUMNS, fill_value=0)

   
    df = scaler.transform(df)

    return df


def get_risk(prob):
    if prob < 0.3:
        return "Low"
    elif prob < 0.7:
        return "Medium"
    else:
        return "High"


def predict_churn(data_dict):

    processed = preprocess_input(data_dict)

    try:
        prob = primary_model.predict_proba(processed)[0][1]
        pred = primary_model.predict(processed)[0]

        if prob < 0.6:
            prob = fallback_lr.predict_proba(processed)[0][1]
            pred = fallback_lr.predict(processed)[0]

    except:
        prob = fallback_dt.predict_proba(processed)[0][1]
        pred = fallback_dt.predict(processed)[0]

    return {
        "prediction": int(pred),
        "probability": float(prob),
        "risk": get_risk(prob)
    }