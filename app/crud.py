from sqlalchemy.orm import Session
from app.database import CustomerDB, PredictionDB
from app.utils import predict_churn



def create_customer(db: Session, data: dict):
    customer = CustomerDB(**data)
    db.add(customer)
    db.commit()
    db.refresh(customer)

    result = predict_churn(data)

    prediction = PredictionDB(
        customer_id=customer.id,
        prediction=result["prediction"],
        probability=result["probability"],
        risk=result["risk"]
    )

    db.add(prediction)
    db.commit()

    return {"customer": customer, "prediction": prediction}



def get_customers(db: Session, risk=None, contract=None):

    customers = db.query(CustomerDB).all()
    preds = db.query(PredictionDB).all()

    pred_map = {p.customer_id: p for p in preds}

    result = []

    for c in customers:
        p = pred_map.get(c.id)

        item = {
            "id": c.id,
            "gender": c.gender,
            "tenure": c.tenure,
            "MonthlyCharges": c.MonthlyCharges,
            "Contract": c.Contract,
            "prediction": p.prediction if p else None,
            "probability": p.probability if p else None,
            "risk": p.risk if p else None
        }

        
        if risk and item["risk"] != risk:
            continue
        if contract and item["Contract"] != contract:
            continue

        result.append(item)

    return result


def get_customer(db: Session, customer_id: int):

    customer = db.query(CustomerDB).filter(CustomerDB.id == customer_id).first()
    if not customer:
        return None

    prediction = db.query(PredictionDB).filter(
        PredictionDB.customer_id == customer_id
    ).first()

    return {
        "id": customer.id,
        "gender": customer.gender,
        "tenure": customer.tenure,
        "MonthlyCharges": customer.MonthlyCharges,
        "Contract": customer.Contract,
        "prediction": prediction.prediction if prediction else None,
        "probability": prediction.probability if prediction else None,
        "risk": prediction.risk if prediction else None
    }


def update_customer(db: Session, customer_id: int, data: dict):

    customer = db.query(CustomerDB).filter(CustomerDB.id == customer_id).first()
    if not customer:
        return None

    for key, value in data.items():
        setattr(customer, key, value)

    db.commit()
    db.refresh(customer)

    result = predict_churn(data)

    prediction = db.query(PredictionDB).filter(
        PredictionDB.customer_id == customer_id
    ).first()

    if prediction:
        prediction.prediction = result["prediction"]
        prediction.probability = result["probability"]
        prediction.risk = result["risk"]
    else:
        prediction = PredictionDB(
            customer_id=customer_id,
            prediction=result["prediction"],
            probability=result["probability"],
            risk=result["risk"]
        )
        db.add(prediction)

    db.commit()

    return {"customer": customer, "prediction": prediction}


def delete_customer(db: Session, customer_id: int):

    customer = db.query(CustomerDB).filter(CustomerDB.id == customer_id).first()
    if not customer:
        return False

    db.query(PredictionDB).filter(
        PredictionDB.customer_id == customer_id
    ).delete()

    db.delete(customer)
    db.commit()

    return True


def get_dashboard(db: Session):

    customers = db.query(CustomerDB).all()
    preds = db.query(PredictionDB).all()

    total = len(customers)

    if total == 0:
        return {}

    churn = sum([p.prediction for p in preds])
    avg = sum([c.MonthlyCharges for c in customers]) / total

    return {
        "total_customers": total,
        "churn_percentage": round((churn / total) * 100, 2),
        "avg_monthly_charges": round(avg, 2),
        "high_risk_customers": [p.customer_id for p in preds if p.risk == "High"]
    }


def get_stats(db: Session):

    preds = db.query(PredictionDB).all()

    churn = sum([p.prediction for p in preds])
    non_churn = len(preds) - churn

    return {
        "churn": churn,
        "non_churn": non_churn
    }


def get_high_risk(db: Session):
    preds = db.query(PredictionDB).filter(PredictionDB.risk == "High").all()
    return [p.customer_id for p in preds]