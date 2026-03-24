import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import random
from datetime import datetime

# ─────────────────────────────────────────────
#  PAGE CONFIGURATION
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ChurnIQ Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS — Dark/Premium Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0f1117;
    color: #e2e8f0;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1d2e 0%, #111827 100%);
    border-right: 1px solid #2d3748;
}
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #7c86ff;
}

/* Metric Cards */
[data-testid="metric-container"] {
    background: linear-gradient(135deg, #1e2438 0%, #1a1f35 100%);
    border: 1px solid #2d3748;
    border-radius: 12px;
    padding: 1rem !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}
[data-testid="metric-container"] [data-testid="stMetricLabel"] {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #94a3b8;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 1.8rem;
    font-weight: 700;
    color: #e2e8f0;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #1e2438;
    border-radius: 10px;
    gap: 4px;
    padding: 6px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #94a3b8;
    font-size: 0.82rem;
    font-weight: 500;
    padding: 6px 18px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #4f6ef7 0%, #7c86ff 100%) !important;
    color: white !important;
    box-shadow: 0 0 15px rgba(79,110,247,0.4);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #4f6ef7 0%, #7c86ff 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.2s;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(79,110,247,0.4);
}

/* Dataframe */
.stDataFrame {
    border-radius: 10px;
    overflow: hidden;
}

/* Alerts / Info boxes */
.stAlert {
    border-radius: 10px;
}

/* Card-style containers */
.card {
    background: linear-gradient(135deg, #1e2438 0%, #1a1f35 100%);
    border: 1px solid #2d3748;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}

/* Header accent bar */
.header-accent {
    height: 4px;
    width: 40px;
    background: linear-gradient(90deg, #4f6ef7, #7c86ff);
    border-radius: 4px;
    margin-bottom: 6px;
}

/* Risk badge colors */
.risk-high   { color: #f87171; font-weight: 700; }
.risk-medium { color: #fbbf24; font-weight: 700; }
.risk-low    { color: #34d399; font-weight: 700; }

/* Horizontal rule */
hr {
    border-color: #2d3748;
    margin: 1.2rem 0;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
API_BASE = "http://localhost:8000"

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
@st.cache_data(ttl=30)
def fetch_customers(risk=None, contract=None):
    """Fetch customers from the API. Falls back to demo data if API is down."""
    try:
        params = {}
        if risk and risk != "All":
            params["risk"] = risk
        if contract and contract != "All":
            params["contract"] = contract
        r = requests.get(f"{API_BASE}/customers", params=params, timeout=4)
        r.raise_for_status()
        return r.json(), True
    except Exception:
        return generate_demo_data(), False

@st.cache_data(ttl=30)
def fetch_stats():
    try:
        r = requests.get(f"{API_BASE}/dashboard/stats", timeout=4)
        r.raise_for_status()
        return r.json(), True
    except Exception:
        return None, False

@st.cache_data(ttl=30)
def fetch_dashboard():
    try:
        r = requests.get(f"{API_BASE}/dashboard", timeout=4)
        r.raise_for_status()
        return r.json(), True
    except Exception:
        return None, False

def post_customer(payload: dict):
    try:
        r = requests.post(f"{API_BASE}/customers", json=payload, timeout=8)
        r.raise_for_status()
        return r.json(), None
    except Exception as e:
        return None, str(e)

def post_predict(payload: dict):
    try:
        r = requests.post(f"{API_BASE}/predict", json=payload, timeout=8)
        r.raise_for_status()
        return r.json(), None
    except Exception as e:
        return None, str(e)

def generate_demo_data():
    """Generate plausible demo data when the backend is offline."""
    random.seed(42)
    genders   = ["Male", "Female"]
    contracts = ["Month-to-month", "One year", "Two year"]
    risks     = ["High", "Medium", "Low"]
    records   = []
    for i in range(120):
        r = random.choices(risks, weights=[0.3, 0.4, 0.3])[0]
        records.append({
            "id": i + 1,
            "gender": random.choice(genders),
            "tenure": random.randint(1, 72),
            "MonthlyCharges": round(random.uniform(20, 110), 2),
            "Contract": random.choices(contracts, weights=[0.5, 0.3, 0.2])[0],
            "prediction": 1 if r == "High" else 0,
            "probability": round(random.uniform(0.5, 0.99) if r == "High"
                                 else random.uniform(0.01, 0.49), 3),
            "risk": r,
        })
    return records

def build_stats(data: list[dict]):
    if not data:
        return {"total": 0, "churn_rate": 0.0, "avg_charges": 0.0, "high_risk": 0}
    total      = len(data)
    churned    = sum(1 for d in data if d.get("prediction") == 1)
    avg_chg    = sum(d.get("MonthlyCharges", 0) for d in data) / total
    high_risk  = sum(1 for d in data if d.get("risk") == "High")
    return {
        "total":      total,
        "churn_rate": round((churned / total) * 100, 1),
        "avg_charges": round(avg_chg, 2),
        "high_risk":  high_risk,
    }

# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 ChurnIQ")
    st.markdown("<div class='header-accent'></div>", unsafe_allow_html=True)
    st.markdown("*Real-time ML Customer Churn Intelligence*")
    st.divider()

    st.markdown("### 🎛️ Filters")
    risk_filter     = st.multiselect("Risk Level",     ["High", "Medium", "Low"],     default=["High", "Medium", "Low"])
    contract_filter = st.multiselect("Contract Type",  ["Month-to-month", "One year", "Two year"], default=["Month-to-month", "One year", "Two year"])

    st.divider()

    # auto-refresh toggle
    auto_refresh = st.toggle("🔄 Auto Refresh (30s)", value=False)
    if auto_refresh:
        time.sleep(0.1)
        st.cache_data.clear()
        st.rerun()

    if st.button("🔃 Refresh Now", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.markdown("### 🔗 API Status")

    # quick health check
    try:
        hc = requests.get(f"{API_BASE}/health", timeout=2)
        if hc.status_code == 200:
            st.success("✅ Backend Online")
            api_live = True
        else:
            st.error("❌ Backend Error")
            api_live = False
    except Exception:
        st.warning("⚠️ Backend Offline (demo mode)")
        api_live = False

    st.divider()
    st.caption(f"Last refresh: {datetime.now().strftime('%H:%M:%S')}")
    st.caption("ChurnIQ Analytics v1.0")

# ─────────────────────────────────────────────
#  MAIN CONTENT
# ─────────────────────────────────────────────

# ── Header
st.markdown("""
<div style='display:flex; align-items:center; gap:12px; margin-bottom:6px;'>
    <div style='height:36px; width:5px; border-radius:4px;
                background:linear-gradient(180deg,#4f6ef7,#7c86ff);'></div>
    <h1 style='margin:0; font-size:1.7rem; font-weight:700; letter-spacing:-0.5px;'>
        ChurnIQ Analytics
    </h1>
    <span style='background:linear-gradient(135deg,#4f6ef7,#7c86ff);
                 color:white; border-radius:20px; padding:2px 10px;
                 font-size:0.7rem; font-weight:600; letter-spacing:.1em;'>LIVE</span>
</div>
<p style='margin:0 0 24px 17px; color:#94a3b8; font-size:0.8rem;
          letter-spacing:.15em; text-transform:uppercase; font-family:monospace;'>
    Real-Time ML-Powered Customer Churn Intelligence
</p>
""", unsafe_allow_html=True)

# ── Fetch data
raw_data, data_live = fetch_customers()

# Apply local filters (in case API doesn't support them in offline mode)
data = [d for d in raw_data
        if d.get("risk")     in risk_filter
        and d.get("Contract") in contract_filter]

stats = build_stats(data)

# ── Metrics row
c1, c2, c3, c4 = st.columns(4)
c1.metric("👥 Total Customers",    stats["total"],
          help="Filtered customer count")
c2.metric("📉 Churn Rate",         f"{stats['churn_rate']}%",
          delta=f"{stats['churn_rate'] - 26.5:.1f}% vs baseline")
c3.metric("💵 Avg Monthly Charges", f"${stats['avg_charges']}",
          help="Average monthly billing per customer")
c4.metric("⚠️ High Risk Alerts",   stats["high_risk"],
          delta="-" if stats["high_risk"] == 0 else f"{stats['high_risk']} need attention",
          delta_color="inverse")

st.divider()

# ─────────────────────────────────────────────
#  TABS
# ─────────────────────────────────────────────
tab_overview, tab_analysis, tab_risk, tab_data, tab_add = st.tabs(
    ["📈 Overview", "🥧 Analysis", "🛡️ Risk Insights", "📋 Data Table", "➕ Add Customer"]
)

df = pd.DataFrame(data) if data else pd.DataFrame()

# ══════════════════════════════════════════════
#  TAB 1 — OVERVIEW
# ══════════════════════════════════════════════
with tab_overview:
    if df.empty:
        st.info("No data available for the current filters.")
    else:
        col_l, col_r = st.columns([2, 1])

        with col_l:
            st.markdown("#### Churn Probability Distribution")
            prob_df = df[["probability"]].dropna()
            if not prob_df.empty:
                fig = px.histogram(
                    prob_df, x="probability", nbins=20,
                    color_discrete_sequence=["#4f6ef7"],
                    template="plotly_dark",
                    labels={"probability": "Churn Probability"},
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter", color="#e2e8f0"),
                    margin=dict(l=0, r=0, t=10, b=0),
                    showlegend=False,
                )
                st.plotly_chart(fig, use_container_width=True)

        with col_r:
            st.markdown("#### Churn vs Retained")
            churned     = int(df["prediction"].sum()) if "prediction" in df.columns else 0
            not_churned = len(df) - churned
            pie_fig = go.Figure(go.Pie(
                labels=["Churned", "Retained"],
                values=[churned, not_churned],
                hole=0.55,
                marker_colors=["#f87171", "#34d399"],
                textinfo="label+percent",
                hovertemplate="%{label}: %{value}<extra></extra>",
            ))
            pie_fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#e2e8f0"),
                margin=dict(l=0, r=0, t=0, b=0),
                showlegend=False,
            )
            st.plotly_chart(pie_fig, use_container_width=True)

        st.markdown("#### Monthly Charges by Tenure")
        if "tenure" in df.columns and "MonthlyCharges" in df.columns:
            scatter_fig = px.scatter(
                df, x="tenure", y="MonthlyCharges",
                color="risk",
                color_discrete_map={"High": "#f87171", "Medium": "#fbbf24", "Low": "#34d399"},
                hover_data=["Contract", "gender"],
                template="plotly_dark",
                labels={"tenure": "Tenure (months)", "MonthlyCharges": "Monthly Charges ($)"},
            )
            scatter_fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#e2e8f0"),
                margin=dict(l=0, r=0, t=10, b=0),
            )
            st.plotly_chart(scatter_fig, use_container_width=True)

# ══════════════════════════════════════════════
#  TAB 2 — ANALYSIS
# ══════════════════════════════════════════════
with tab_analysis:
    if df.empty:
        st.info("No data available for the current filters.")
    else:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Customers by Contract Type")
            if "Contract" in df.columns:
                ct = df["Contract"].value_counts().reset_index()
                ct.columns = ["Contract", "Count"]
                bar1 = px.bar(ct, x="Contract", y="Count",
                              color="Count", color_continuous_scale="Blues",
                              template="plotly_dark")
                bar1.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                                   plot_bgcolor="rgba(0,0,0,0)",
                                   font=dict(family="Inter", color="#e2e8f0"),
                                   margin=dict(l=0, r=0, t=10, b=0),
                                   coloraxis_showscale=False)
                st.plotly_chart(bar1, use_container_width=True)

        with col2:
            st.markdown("#### Customers by Gender")
            if "gender" in df.columns:
                gd = df["gender"].value_counts().reset_index()
                gd.columns = ["Gender", "Count"]
                pie2 = px.pie(gd, names="Gender", values="Count",
                              color_discrete_sequence=["#4f6ef7", "#7c86ff"],
                              template="plotly_dark", hole=0.4)
                pie2.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                                   font=dict(family="Inter", color="#e2e8f0"),
                                   margin=dict(l=0, r=0, t=10, b=0))
                st.plotly_chart(pie2, use_container_width=True)

        st.markdown("#### Churn Rate by Contract Type")
        if "prediction" in df.columns and "Contract" in df.columns:
            churn_by_contract = (
                df.groupby("Contract")["prediction"]
                  .agg(["sum", "count"])
                  .reset_index()
            )
            churn_by_contract.columns = ["Contract", "Churned", "Total"]
            churn_by_contract["Churn Rate (%)"] = (
                churn_by_contract["Churned"] / churn_by_contract["Total"] * 100
            ).round(1)
            bar3 = px.bar(churn_by_contract, x="Contract", y="Churn Rate (%)",
                          color="Churn Rate (%)", color_continuous_scale="Reds",
                          template="plotly_dark", text="Churn Rate (%)")
            bar3.update_traces(texttemplate='%{text}%', textposition='outside')
            bar3.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                               plot_bgcolor="rgba(0,0,0,0)",
                               font=dict(family="Inter", color="#e2e8f0"),
                               margin=dict(l=0, r=0, t=10, b=0),
                               coloraxis_showscale=False)
            st.plotly_chart(bar3, use_container_width=True)

# ══════════════════════════════════════════════
#  TAB 3 — RISK INSIGHTS
# ══════════════════════════════════════════════
with tab_risk:
    if df.empty:
        st.info("No data available for the current filters.")
    else:
        col_a, col_b = st.columns([1, 1])

        with col_a:
            st.markdown("#### Risk Level Distribution")
            if "risk" in df.columns:
                risk_counts = df["risk"].value_counts().reset_index()
                risk_counts.columns = ["Risk", "Count"]
                risk_pie = px.pie(risk_counts, names="Risk", values="Count",
                                  color="Risk",
                                  color_discrete_map={"High": "#f87171",
                                                      "Medium": "#fbbf24",
                                                      "Low": "#34d399"},
                                  template="plotly_dark", hole=0.5)
                risk_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                                       font=dict(family="Inter", color="#e2e8f0"),
                                       margin=dict(l=0, r=0, t=10, b=0))
                st.plotly_chart(risk_pie, use_container_width=True)

        with col_b:
            st.markdown("#### Avg Monthly Charges by Risk")
            if "risk" in df.columns and "MonthlyCharges" in df.columns:
                avg_charges = df.groupby("risk")["MonthlyCharges"].mean().reset_index()
                avg_charges.columns = ["Risk", "Avg Monthly Charges"]
                sort_order = ["High", "Medium", "Low"]
                avg_charges["Risk"] = pd.Categorical(avg_charges["Risk"], categories=sort_order, ordered=True)
                avg_charges = avg_charges.sort_values("Risk")
                bar_risk = px.bar(avg_charges, x="Risk", y="Avg Monthly Charges",
                                  color="Risk",
                                  color_discrete_map={"High": "#f87171",
                                                      "Medium": "#fbbf24",
                                                      "Low": "#34d399"},
                                  template="plotly_dark")
                bar_risk.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                                       plot_bgcolor="rgba(0,0,0,0)",
                                       font=dict(family="Inter", color="#e2e8f0"),
                                       margin=dict(l=0, r=0, t=10, b=0),
                                       showlegend=False)
                st.plotly_chart(bar_risk, use_container_width=True)

        # High risk customer list
        st.markdown("#### ⚠️ High Risk Customers")
        high_risk_df = df[df["risk"] == "High"] if "risk" in df.columns else pd.DataFrame()
        if high_risk_df.empty:
            st.success("✅ No high-risk customers found for the current filters.")
        else:
            display_cols = [c for c in ["id", "gender", "tenure", "MonthlyCharges",
                                        "Contract", "probability", "risk"] if c in high_risk_df.columns]
            st.dataframe(
                high_risk_df[display_cols].sort_values("probability", ascending=False)
                    .reset_index(drop=True),
                use_container_width=True,
            )

# ══════════════════════════════════════════════
#  TAB 4 — DATA TABLE
# ══════════════════════════════════════════════
with tab_data:
    st.markdown("#### 📋 Customer Data")

    if df.empty:
        st.info("No data available for the current filters.")
    else:
        # Search
        search = st.text_input("🔍 Search by Contract or Gender", placeholder="e.g., Month-to-month")
        disp_df = df.copy()
        if search:
            mask = disp_df.apply(
                lambda row: row.astype(str).str.contains(search, case=False).any(), axis=1
            )
            disp_df = disp_df[mask]

        col_order = [c for c in ["id", "gender", "tenure", "MonthlyCharges",
                                 "Contract", "probability", "risk", "prediction"]
                     if c in disp_df.columns]

        def risk_color(val):
            colors = {"High": "color: #f87171; font-weight:700",
                      "Medium": "color: #fbbf24; font-weight:700",
                      "Low": "color: #34d399; font-weight:700"}
            return colors.get(val, "")

        styled = (
            disp_df[col_order]
            .reset_index(drop=True)
            .style
            .applymap(risk_color, subset=["risk"] if "risk" in col_order else [])
            .format({"probability": "{:.2%}", "MonthlyCharges": "${:.2f}"} )
        )

        st.dataframe(styled, use_container_width=True, height=420)
        st.caption(f"Showing {len(disp_df)} of {len(df)} customers")

        csv = disp_df[col_order].to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export CSV", csv, "customers.csv", "text/csv",
                           use_container_width=True)

# ══════════════════════════════════════════════
#  TAB 5 — ADD CUSTOMER / PREDICT
# ══════════════════════════════════════════════
with tab_add:
    st.markdown("#### ➕ Add New Customer & Predict Churn")
    st.markdown("Fill in the customer details below. The ML model will predict the churn risk.")

    with st.form("add_customer_form", clear_on_submit=False):
        col1, col2, col3 = st.columns(3)

        with col1:
            gender          = st.selectbox("Gender",         ["Male", "Female"])
            senior_citizen  = st.selectbox("Senior Citizen", [0, 1], format_func=lambda x: "Yes" if x else "No")
            partner         = st.selectbox("Partner",        ["Yes", "No"])
            dependents      = st.selectbox("Dependents",     ["Yes", "No"])
            tenure          = st.slider("Tenure (months)", 1, 72, 12)
            monthly_charges = st.number_input("Monthly Charges ($)", min_value=10.0,
                                              max_value=200.0, value=65.0, step=0.5)

        with col2:
            phone_service   = st.selectbox("Phone Service",    ["Yes", "No"])
            multiple_lines  = st.selectbox("Multiple Lines",   ["Yes", "No", "No phone service"])
            internet_service = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])
            online_security = st.selectbox("Online Security",  ["Yes", "No", "No internet service"])
            online_backup   = st.selectbox("Online Backup",    ["Yes", "No", "No internet service"])

        with col3:
            device_protection = st.selectbox("Device Protection", ["Yes", "No", "No internet service"])
            tech_support      = st.selectbox("Tech Support",      ["Yes", "No", "No internet service"])
            streaming_tv      = st.selectbox("Streaming TV",      ["Yes", "No", "No internet service"])
            streaming_movies  = st.selectbox("Streaming Movies",  ["Yes", "No", "No internet service"])
            contract          = st.selectbox("Contract",          ["Month-to-month", "One year", "Two year"])
            payment_method    = st.selectbox("Payment Method",    [
                "Electronic check", "Mailed check",
                "Bank transfer (automatic)", "Credit card (automatic)"
            ])

        submitted = st.form_submit_button("🚀 Add Customer & Predict", use_container_width=True)

    if submitted:
        payload = {
            "gender":             gender,
            "SeniorCitizen":      senior_citizen,
            "Partner":            partner,
            "Dependents":         dependents,
            "tenure":             tenure,
            "PhoneService":       phone_service,
            "MultipleLines":      multiple_lines,
            "InternetService":    internet_service,
            "OnlineSecurity":     online_security,
            "OnlineBackup":       online_backup,
            "DeviceProtection":   device_protection,
            "TechSupport":        tech_support,
            "StreamingTV":        streaming_tv,
            "StreamingMovies":    streaming_movies,
            "Contract":           contract,
            "MonthlyCharges":     monthly_charges,
            "PaymentMethod":      payment_method,
        }

        if api_live:
            with st.spinner("Submitting to API and running model inference..."):
                result, err = post_customer(payload)
            if err:
                st.error(f"API Error: {err}")
            else:
                pred  = result.get("prediction", {})
                risk  = pred.get("risk", "Unknown")
                prob  = pred.get("probability", 0)
                label = pred.get("prediction", 0)

                st.success("✅ Customer added successfully!")

                r1, r2, r3 = st.columns(3)
                r1.metric("Churn Prediction", "Will Churn 🔴" if label == 1 else "Will Stay 🟢")
                r2.metric("Churn Probability", f"{prob:.1%}")
                r3.metric("Risk Level", risk)

                st.cache_data.clear()
        else:
            # Offline — run predict endpoint if possible, or simulate
            with st.spinner("Running local prediction..."):
                result, err = post_predict(payload)
            if result:
                risk  = result.get("risk", "Unknown")
                prob  = result.get("probability", 0)
                label = result.get("prediction", 0)

                st.info("⚠️ Backend offline — prediction only (customer not saved).")
                r1, r2, r3 = st.columns(3)
                r1.metric("Churn Prediction", "Will Churn 🔴" if label == 1 else "Will Stay 🟢")
                r2.metric("Churn Probability", f"{prob:.1%}")
                r3.metric("Risk Level", risk)
            else:
                st.warning("Backend is offline. Could not run prediction. Please start the FastAPI server first.")

# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.divider()
st.markdown("""
<div style='text-align:center; color:#475569; font-size:0.75rem; font-family:monospace;'>
    ChurnIQ Analytics — FastAPI + PostgreSQL + ML Pipeline<br>
    <span style='opacity:0.6;'>Logistic Regression · Decision Tree · Fallback Pipeline</span>
</div>
""", unsafe_allow_html=True)
