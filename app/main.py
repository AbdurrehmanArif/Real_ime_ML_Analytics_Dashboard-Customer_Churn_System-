from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.schemas import Customer
import app.crud as crud
from app.utils import predict_churn

app = FastAPI(title="🔥 Churn Prediction PRO API")



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




@app.post("/customers")
def create(customer: Customer, db: Session = Depends(get_db)):
    return crud.create_customer(db, customer.dict())


@app.get("/customers")
def get_all(
    risk: str = Query(None),
    contract: str = Query(None),
    db: Session = Depends(get_db)
):
    return crud.get_customers(db, risk, contract)


@app.get("/customers/{customer_id}")
def get_one(customer_id: int, db: Session = Depends(get_db)):
    data = crud.get_customer(db, customer_id)
    if not data:
        raise HTTPException(404, "Not found")
    return data


@app.put("/customers/{customer_id}")
def update(customer_id: int, customer: Customer, db: Session = Depends(get_db)):
    result = crud.update_customer(db, customer_id, customer.dict())
    if not result:
        raise HTTPException(404, "Not found")
    return result


@app.delete("/customers/{customer_id}")
def delete(customer_id: int, db: Session = Depends(get_db)):
    if not crud.delete_customer(db, customer_id):
        raise HTTPException(404, "Not found")
    return {"message": "Deleted successfully"}




@app.post("/predict")
def predict(customer: Customer):
    return predict_churn(customer.dict())


@app.post("/customers/{customer_id}/predict")
def repredict(customer_id: int, db: Session = Depends(get_db)):
    data = crud.get_customer(db, customer_id)
    if not data:
        raise HTTPException(404, "Not found")

    return predict_churn(data)




@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return crud.get_dashboard(db)


@app.get("/dashboard/stats")
def stats(db: Session = Depends(get_db)):
    return crud.get_stats(db)


@app.get("/dashboard/high-risk")
def high_risk(db: Session = Depends(get_db)):
    return crud.get_high_risk(db)




@app.get("/export")
def export(db: Session = Depends(get_db)):
    return crud.get_customers(db)




@app.get("/health")
def health():
    return {"status": "API is running "}


@app.get("/model-info")
def model_info():
    return {
        "model": "Logistic Regression",
        "fallback": ["Logistic Regression", "Decision Tree"],
        "status": "active"
    }