# 🔥 ChurnIQ — Real-Time ML Analytics Dashboard

> **Customer Churn Prediction System** — End-to-end ML pipeline with FastAPI backend, PostgreSQL database, and interactive Streamlit dashboard.

---

## 📸 System Overview

```
User Input (Streamlit / API)
         ↓
   FastAPI Backend
         ↓
  PostgreSQL Storage
         ↓
  Data Preprocessing
  (pd.get_dummies + StandardScaler)
         ↓
  ML Prediction Pipeline
  (Primary → Fallback LR → Fallback DT)
         ↓
  Store Prediction + Risk Score
         ↓
  Live Dashboard Visualization
```

---

## 🧩 Tech Stack

| Layer       | Technology                          |
|-------------|--------------------------------------|
| Dashboard   | Streamlit + Plotly                   |
| Backend API | FastAPI + Uvicorn                    |
| Database    | PostgreSQL + SQLAlchemy ORM          |
| ML Models   | Scikit-learn (LogReg + Decision Tree)|
| Data        | Pandas + NumPy                       |
| Config      | python-dotenv                        |

---

## 📁 Project Structure

```
Task_10_ChurnSystem/
│
├── dashboard/
│   └── app.py                  ← Streamlit dashboard (this file)
│
├── app/
│   ├── main.py                 ← FastAPI routes
│   ├── database.py             ← SQLAlchemy models + DB connection
│   ├── schemas.py              ← Pydantic input validation
│   ├── crud.py                 ← Database operations
│   ├── utils.py                ← Preprocessing + prediction logic
│   └── model_loder.py          ← Model loading (joblib)
│
├── models/
│   ├── primary_model.pkl       ← Primary Logistic Regression
│   ├── fallback_lr.pkl         ← Fallback Logistic Regression
│   ├── fallback_dt.pkl         ← Fallback Decision Tree
│   └── scaler.pkl              ← StandardScaler
│
├── .env                        ← Environment variables (DB URL)
├── requirements.txt            ← Python dependencies
└── README.md                   ← This file
```

---

## ⚙️ Setup & Installation

### 1. Clone / Extract the Project

```bash
cd Task_10_ChurnSystem
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
pip install streamlit plotly
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/churndb
```

Replace `username`, `password`, and `churndb` with your PostgreSQL credentials.

### 5. Create PostgreSQL Database

```sql
CREATE DATABASE churndb;
```

Tables are created automatically by SQLAlchemy on first run.

### 6. Start the FastAPI Backend

```bash
uvicorn app.main:app --reload
```

API will be live at: `http://127.0.0.1:8000`
Swagger docs at: `http://127.0.0.1:8000/docs`

### 7. Run the Streamlit Dashboard

Open a **new terminal** (keep FastAPI running):

```bash
cd dashboard
streamlit run app.py
```

Dashboard opens at: `http://localhost:8501`

---

## 🗄️ Database Schema

### Table: `customers`

| Column           | Type    | Description              |
|------------------|---------|--------------------------|
| id               | Integer | Primary Key (auto)       |
| gender           | String  | Male / Female            |
| SeniorCitizen    | Integer | 0 or 1                   |
| Partner          | String  | Yes / No                 |
| Dependents       | String  | Yes / No                 |
| tenure           | Integer | Months of service        |
| PhoneService     | String  | Yes / No                 |
| MultipleLines    | String  | Yes / No / No phone svc  |
| InternetService  | String  | Fiber optic / DSL / No   |
| OnlineSecurity   | String  | Yes / No / No internet   |
| OnlineBackup     | String  | Yes / No / No internet   |
| DeviceProtection | String  | Yes / No / No internet   |
| TechSupport      | String  | Yes / No / No internet   |
| StreamingTV      | String  | Yes / No / No internet   |
| StreamingMovies  | String  | Yes / No / No internet   |
| Contract         | String  | Month-to-month / 1yr / 2yr|
| MonthlyCharges   | Float   | Monthly bill amount       |
| PaymentMethod    | String  | Payment type              |

### Table: `predictions`

| Column      | Type    | Description             |
|-------------|---------|-------------------------|
| id          | Integer | Primary Key             |
| customer_id | Integer | Foreign Key → customers |
| prediction  | Integer | 0 = Stay, 1 = Churn     |
| probability | Float   | Churn probability (0–1) |
| risk        | String  | Low / Medium / High     |

---

## 🔗 API Endpoints

### Customer Management

| Method   | Endpoint               | Description                        |
|----------|------------------------|------------------------------------|
| `POST`   | `/customers`           | Add customer + auto-predict        |
| `GET`    | `/customers`           | List all customers with predictions|
| `GET`    | `/customers/{id}`      | Get single customer                |
| `PUT`    | `/customers/{id}`      | Update customer + re-predict       |
| `DELETE` | `/customers/{id}`      | Delete customer + prediction       |

### Prediction

| Method   | Endpoint                      | Description                  |
|----------|-------------------------------|------------------------------|
| `POST`   | `/predict`                    | Predict without saving to DB |
| `POST`   | `/customers/{id}/predict`     | Re-predict for existing      |

### Dashboard & Analytics

| Method   | Endpoint                 | Description                   |
|----------|--------------------------|-------------------------------|
| `GET`    | `/dashboard`             | KPIs: total, churn%, avg bill |
| `GET`    | `/dashboard/stats`       | Churn vs non-churn count      |
| `GET`    | `/dashboard/high-risk`   | High-risk customer IDs        |
| `GET`    | `/export`                | Export all records            |
| `GET`    | `/health`                | API health check              |
| `GET`    | `/model-info`            | Active model info             |

### Example — Add Customer (POST /customers)

```json
{
  "gender": "Male",
  "SeniorCitizen": 0,
  "Partner": "Yes",
  "Dependents": "No",
  "tenure": 24,
  "PhoneService": "Yes",
  "MultipleLines": "No",
  "InternetService": "Fiber optic",
  "OnlineSecurity": "No",
  "OnlineBackup": "Yes",
  "DeviceProtection": "No",
  "TechSupport": "No",
  "StreamingTV": "Yes",
  "StreamingMovies": "No",
  "Contract": "Month-to-month",
  "MonthlyCharges": 75.50,
  "PaymentMethod": "Electronic check"
}
```

### Example Response

```json
{
  "customer": { "id": 1, "gender": "Male", ... },
  "prediction": {
    "prediction": 1,
    "probability": 0.823,
    "risk": "High"
  }
}
```

---

## 🤖 ML Pipeline

### Model Training (done once)

```
Telco Dataset
     ↓
pd.get_dummies()  ← encode categoricals
     ↓
StandardScaler    ← normalize numerics
     ↓
Train/Test Split (80/20)
     ↓
LogisticRegression → primary_model.pkl
LogisticRegression → fallback_lr.pkl
DecisionTreeClassifier → fallback_dt.pkl
StandardScaler     → scaler.pkl
```

### Prediction Pipeline (every request)

```python
# 1. Preprocess
df = pd.get_dummies(input_data)
df = df.reindex(columns=EXPECTED_COLUMNS, fill_value=0)
df = scaler.transform(df)

# 2. Primary model
prob = primary_model.predict_proba(df)[0][1]

# 3. Fallback trigger
if prob < 0.6:
    prob = fallback_lr.predict_proba(df)[0][1]

# 4. Risk scoring
risk = "High"   if prob > 0.68 else
       "Medium" if prob > 0.32 else
       "Low"
```

### Model Performance (Telco Dataset)

| Metric    | Logistic Regression | Decision Tree |
|-----------|--------------------:|:-------------:|
| Accuracy  | ~80%                | ~79%          |
| Precision | ~67%                | ~62%          |
| Recall    | ~55%                | ~51%          |
| AUC-ROC   | ~0.84               | ~0.73         |

> Logistic Regression performs better on this dataset due to linear decision boundaries being sufficient for the feature space. The fallback system ensures robustness.

---

## 📊 Dashboard Features

| Tab            | What it shows                                              |
|----------------|-------------------------------------------------------------|
| Overview        | Churn/risk donuts, contract breakdown, charges histogram   |
| Deep Analysis   | Scatter plot, violin, box plots, trend line, prob histogram|
| Risk Center     | High/Medium risk tables, risk × contract heatmap           |
| Data Explorer   | Searchable/filterable full table with CSV export           |
| Add Customer    | Full form + Quick Predict panel                            |
| API Reference   | All endpoints + ML pipeline documentation                  |

---

## 🧪 Testing the System

### Test 1 — Add a customer and verify prediction

```bash
curl -X POST http://127.0.0.1:8000/customers \
  -H "Content-Type: application/json" \
  -d '{"gender":"Female","SeniorCitizen":0,"Partner":"No",
       "Dependents":"No","tenure":2,"PhoneService":"Yes",
       "MultipleLines":"No","InternetService":"Fiber optic",
       "OnlineSecurity":"No","OnlineBackup":"No",
       "DeviceProtection":"No","TechSupport":"No",
       "StreamingTV":"No","StreamingMovies":"No",
       "Contract":"Month-to-month","MonthlyCharges":95.0,
       "PaymentMethod":"Electronic check"}'
```

### Test 2 — Check dashboard reflects new data

```bash
curl http://127.0.0.1:8000/dashboard
```

### Test 3 — Update customer and verify re-prediction

```bash
curl -X PUT http://127.0.0.1:8000/customers/1 \
  -H "Content-Type: application/json" \
  -d '{"Contract":"Two year", "tenure":36, ...}'
```

### Test 4 — Health check

```bash
curl http://127.0.0.1:8000/health
# {"status": "API is running "}
```

---

## 🔧 Troubleshooting

| Error                        | Fix                                                  |
|------------------------------|------------------------------------------------------|
| `DATABASE_URL not set`       | Create `.env` file with correct PostgreSQL URL       |
| `ModuleNotFoundError`        | Run `pip install -r requirements.txt`                |
| `Connection refused :8000`   | Start FastAPI: `uvicorn app.main:app --reload`       |
| `KeyError in utils.py`       | Ensure scaler.pkl columns match input features       |
| `Streamlit shows Demo Mode`  | FastAPI server is not running — start it first       |
| `plotly not found`           | Run `pip install plotly`                             |

---

## 📦 requirements.txt

```
fastapi
uvicorn
sqlalchemy
psycopg2-binary
pandas
scikit-learn
joblib
python-dotenv
streamlit
plotly
requests
```

---

## 🎓 Learning Outcomes

After completing this project you understand:

1. **ML in Production** — How trained models serve real-time predictions via APIs
2. **Data Flow** — How data moves: Input → DB → Preprocessing → ML → Response → Dashboard
3. **Backend + ML Integration** — FastAPI as the controller between data, models, and UI
4. **Database Design** — Normalized relational schema with foreign key relationships
5. **Fallback Strategy** — Robust prediction with primary + fallback model chain
6. **Risk Scoring** — Converting probabilities into actionable business intelligence

---

## 👨‍💻 Author

Built as **Task 10 — Real-Time ML Analytics Dashboard**
Telco Customer Churn Dataset · Kaggle

---

*ChurnIQ — FastAPI + PostgreSQL + Scikit-learn + Streamlit*
