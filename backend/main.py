from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import pandas as pd
import json
from pathlib import Path

import joblib
import shap

import os
from dotenv import load_dotenv

from google import genai
from pydantic import BaseModel


# =========================================================
# ENVIRONMENT / GEMINI
# =========================================================

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# =========================================================
# COPILOT REQUEST MODEL
# =========================================================

class CopilotRequest(BaseModel):

    customer_id: str
    tenure_months: int
    contract: str
    monthly_charges: float
    churn_status: str
    risk_tier: str
    churn_probability: float
    churn_reason: str

    # SHAP explanation from Customer 360
    shap_features: list[dict]


# =========================================================
# AI CHAT REQUEST MODEL
# =========================================================

class ChatRequest(BaseModel):

    message: str

# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI()


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# PROJECT PATH
# =========================================================

# main.py
#   ↓ parent
# backend
#   ↓ parent
# CHURN PROJECT

BASE_DIR = Path(__file__).resolve().parent.parent


# =========================================================
# DATASET PATH
# =========================================================

DATASET_PATH = BASE_DIR / "telecom_final_table.csv"


# =========================================================
# MACHINE LEARNING FILES
# =========================================================

MODEL_PATH = BASE_DIR / "logistic_regression_model.pkl"

SCALER_PATH = BASE_DIR / "scaler.pkl"

FEATURES_PATH = BASE_DIR / "ml_features.pkl"

SHAP_BACKGROUND_PATH = BASE_DIR / "shap_background.pkl"


# =========================================================
# LOAD ML MODEL AND PREPROCESSING FILES
# =========================================================

lr_model = joblib.load(MODEL_PATH)

scaler = joblib.load(SCALER_PATH)

ml_features = joblib.load(FEATURES_PATH)

shap_background = joblib.load(SHAP_BACKGROUND_PATH)


print("Logistic Regression model loaded successfully!")

print(
    f"Number of ML features loaded: {len(ml_features)}"
)


# =========================================================
# CREATE SHAP EXPLAINER
# =========================================================

shap_explainer = shap.LinearExplainer(
    lr_model,
    shap_background
)

print("SHAP explainer created successfully!")


# =========================================================
# LOAD DATASET
# =========================================================

df = pd.read_csv(DATASET_PATH)

print(
    f"Dataset loaded successfully: {df.shape}"
)


# =========================================================
# ML INPUT COLUMNS
# =========================================================

# These are the original columns used to train
# the machine learning model.

ml_input_columns = [

    'gender',

    'senior_citizen',

    'partner',

    'dependents',

    'tenure_months',

    'phone_service',

    'multiple_lines',

    'internet_service',

    'online_security',

    'online_backup',

    'device_protection',

    'tech_support',

    'streaming_tv',

    'streaming_movies',

    'contract',

    'paperless_billing',

    'payment_method',

    'monthly_charges',

    'total_charges'

]


# =========================================================
# CREATE ENCODED DATASET FOR ML
# =========================================================

# IMPORTANT:
# We reproduce the same preprocessing used in the notebook.

df_ml_ready = df[ml_input_columns].copy()


df_ml_encoded = pd.get_dummies(
    df_ml_ready,
    drop_first=True
)


# Make sure columns exactly match the features
# used during model training.

df_ml_encoded = df_ml_encoded.reindex(
    columns=ml_features,
    fill_value=0
)


# The notebook used astype(int) after get_dummies().
# We reproduce that preprocessing here so that
# production data matches the trained model.

df_ml_encoded = df_ml_encoded.astype(int)


print(
    f"Encoded ML dataset shape: {df_ml_encoded.shape}"
)


# =========================================================
# HELPER FUNCTION
# =========================================================

def prepare_customer_for_ml(customer_index):

    """
    Prepare one customer for the ML model.

    The customer is selected from the already encoded
    dataset so that the exact same 30 features are used.
    """

    customer_features = df_ml_encoded.loc[
        [customer_index]
    ]

    return customer_features


# =========================================================
# HOME API
# =========================================================

@app.get("/")
def home():

    return {
        "message": "ChurnIQ Backend is running"
    }


# =========================================================
# GET ALL CUSTOMERS
# =========================================================

@app.get("/api/customers")
def get_customers():

    # Convert DataFrame into JSON-safe records

    customers = json.loads(
        df.to_json(orient="records")
    )

    return customers


# =========================================================
# GET SINGLE CUSTOMER
# =========================================================

@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str):

    # Find customer

    customer = df[
        df["customerid"] == customer_id
    ]


    # Customer does not exist

    if customer.empty:

        return {
            "error": "Customer not found"
        }


    # Convert customer row to JSON

    customer_data = json.loads(
        customer.to_json(
            orient="records"
        )
    )


    # Return first matching customer

    return customer_data[0]


# =========================================================
# SHAP + ML EXPLANATION
# =========================================================

@app.get("/api/customers/{customer_id}/shap")
def get_customer_shap(customer_id: str):

    # -----------------------------------------------------
    # STEP 1: FIND CUSTOMER
    # -----------------------------------------------------

    customer = df[
        df["customerid"] == customer_id
    ]


    if customer.empty:

        return {
            "error": "Customer not found"
        }


    # -----------------------------------------------------
    # STEP 2: GET ORIGINAL DATAFRAME INDEX
    # -----------------------------------------------------

    customer_index = customer.index[0]


    # -----------------------------------------------------
    # STEP 3: PREPARE CUSTOMER FOR ML
    # -----------------------------------------------------

    customer_features = prepare_customer_for_ml(
        customer_index
    )


    # -----------------------------------------------------
    # STEP 4: SCALE CUSTOMER FEATURES
    # -----------------------------------------------------

    customer_scaled = scaler.transform(
        customer_features
    )


    # Convert back to DataFrame
    # so feature names are preserved.

    customer_scaled = pd.DataFrame(
        customer_scaled,
        columns=ml_features
    )


    # -----------------------------------------------------
    # STEP 5: ML PREDICTION
    # -----------------------------------------------------

    churn_probability = lr_model.predict_proba(
        customer_scaled
    )[0][1]


    churn_prediction = lr_model.predict(
        customer_scaled
    )[0]


    # -----------------------------------------------------
    # STEP 6: SHAP EXPLANATION
    # -----------------------------------------------------

    shap_explanation = shap_explainer(
        customer_scaled
    )


    # SHAP values for this customer

    shap_values = shap_explanation.values[0]


    # -----------------------------------------------------
    # STEP 7: CREATE FEATURE IMPACT LIST
    # -----------------------------------------------------

    shap_data = []


    for feature, value in zip(
        ml_features,
        shap_values
    ):

        shap_data.append({

            "feature": feature,

            "shap_value": float(value),

            "impact": (
                "increases churn"
                if value > 0
                else "decreases churn"
            )

        })


    # -----------------------------------------------------
    # STEP 8: SORT BY IMPORTANCE
    # -----------------------------------------------------

    shap_data.sort(
        key=lambda x: abs(
            x["shap_value"]
        ),
        reverse=True
    )


    # -----------------------------------------------------
    # STEP 9: RETURN TOP FEATURES
    # -----------------------------------------------------

    return {

        "customer_id": customer_id,

        "model_churn_probability":
            round(
                float(churn_probability),
                4
            ),

        "model_prediction":
            int(churn_prediction),

        "top_features":
            shap_data[:10]

    }


# =========================================================
# DASHBOARD KPIs
# =========================================================

@app.get("/api/dashboard")
def get_dashboard():

    # Total customers

    total_customers = len(df)


    # Risk counts

    high_risk = len(
        df[
            df["Risk_Tier"] == "High Risk"
        ]
    )

    medium_risk = len(
        df[
            df["Risk_Tier"] == "Medium Risk"
        ]
    )

    low_risk = len(
        df[
            df["Risk_Tier"] == "Low Risk"
        ]
    )


    # Churn rate

    churn_rate = (
        df["churn_value"].mean() * 100
    )


    # Revenue at risk

    revenue_at_risk = df.loc[
        df["Risk_Tier"] == "High Risk",
        "monthly_charges"
    ].sum()


    return {

        "total_customers":
            total_customers,

        "high_risk":
            high_risk,

        "medium_risk":
            medium_risk,

        "low_risk":
            low_risk,

        "churn_rate":
            round(
                churn_rate,
                2
            ),

        "revenue_at_risk":
            round(
                revenue_at_risk,
                2
            )

    }


# =========================================================
# CHURN BY CONTRACT
# =========================================================

@app.get("/api/churn-by-contract")
def churn_by_contract():

    contract_data = (

        df.groupby(
            "contract"
        )["churn_value"]

        .mean()

        .reset_index()

    )


    contract_data[
        "churn_rate"
    ] = (
        contract_data[
            "churn_value"
        ] * 100
    )


    contract_data = contract_data[
        [
            "contract",
            "churn_rate"
        ]
    ]


    return contract_data.to_dict(
        orient="records"
    )


# =========================================================
# RISK DISTRIBUTION
# =========================================================

@app.get("/api/risk-distribution")
def risk_distribution():

    risk_data = (

        df["Risk_Tier"]

        .value_counts()

        .reset_index()

    )


    risk_data.columns = [
        "risk",
        "count"
    ]


    return risk_data.to_dict(
        orient="records"
    )


# =========================================================
# CHURN BY TENURE
# =========================================================

@app.get("/api/churn-by-tenure")
def churn_by_tenure():

    tenure_data = (

        df.groupby(
            "tenure_group"
        )["churn_value"]

        .mean()

        .reset_index()

    )


    tenure_data[
        "churn_rate"
    ] = (
        tenure_data[
            "churn_value"
        ] * 100
    )


    tenure_data = tenure_data[
        [
            "tenure_group",
            "churn_rate"
        ]
    ]


    return tenure_data.to_dict(
        orient="records"
    )


# =========================================================
# GEMINI COPILOT
# =========================================================

@app.post("/api/copilot")
def generate_call_strategy(customer: CopilotRequest):

    # Convert SHAP features into readable text

    shap_text = "\n".join(
        [
            f"- {item['feature']}: "
            f"{item['shap_value']:+.4f} "
            f"({item['impact']})"
            for item in customer.shap_features
        ]
    )


    prompt = f"""
    You are a telecom customer retention specialist.

    Generate a personalized retention call strategy
    for the following customer.

    CUSTOMER INFORMATION

    Customer ID: {customer.customer_id}
    Tenure: {customer.tenure_months} months
    Contract: {customer.contract}
    Monthly Charges: ${customer.monthly_charges}
    Churn Status: {customer.churn_status}
    Risk Tier: {customer.risk_tier}
    Churn Probability: {customer.churn_probability * 100:.2f}%
    Churn Reason: {customer.churn_reason}


    MACHINE LEARNING EXPLANATION

    The ML model predicts this customer's churn risk
    with the probability given above.

    TOP SHAP CHURN DRIVERS:

    {shap_text}


    SHAP INTERPRETATION

    Positive SHAP values indicate that the feature
    pushes the model prediction toward churn.

    Negative SHAP values indicate that the feature
    pushes the model prediction away from churn.

    Do not interpret SHAP values as percentages.


    RETENTION STRATEGY

    Use the customer's profile, ML prediction,
    churn reason, and SHAP drivers to generate
    a practical retention strategy.

    Create a strategy containing:

    1. Call Objective
    2. Opening Statement
    3. Key Questions to Ask
    4. Main Customer Concern
    5. Recommended Retention Action
    6. Closing Statement

    The recommended action should be connected
    to the strongest relevant churn drivers.

    Keep the strategy concise, professional and
    specific to this customer.

    Do not invent customer information that is
    not provided.
    """


    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )


    return {
        "customer_id": customer.customer_id,
        "call_strategy": response.text
    }



# =========================================================
# AI CHAT
# =========================================================

@app.post("/api/chat")
def ai_chat(request: ChatRequest):

    user_question = request.message.strip()

    # -----------------------------------------------------
    # BASIC DATASET INFORMATION
    # -----------------------------------------------------

    total_customers = len(df)

    churned_customers = int(
        df["churn_value"].sum()
    )

    churn_rate = (
        df["churn_value"].mean() * 100
    )

    high_risk_customers = int(
        (df["Risk_Tier"] == "High Risk").sum()
    )

    medium_risk_customers = int(
        (df["Risk_Tier"] == "Medium Risk").sum()
    )

    low_risk_customers = int(
        (df["Risk_Tier"] == "Low Risk").sum()
    )


    # -----------------------------------------------------
    # CONTRACT CHURN ANALYSIS
    # -----------------------------------------------------

    contract_analysis = (
        df.groupby("contract")["churn_value"]
        .mean()
        .sort_values(ascending=False)
        * 100
    )

    contract_text = "\n".join(
        [
            f"{contract}: {rate:.2f}% churn rate"
            for contract, rate
            in contract_analysis.items()
        ]
    )


    # -----------------------------------------------------
    # TENURE CHURN ANALYSIS
    # -----------------------------------------------------

    tenure_analysis = (
        df.groupby("tenure_group")["churn_value"]
        .mean()
        .sort_values(ascending=False)
        * 100
    )

    tenure_text = "\n".join(
        [
            f"{tenure}: {rate:.2f}% churn rate"
            for tenure, rate
            in tenure_analysis.items()
        ]
    )


    # -----------------------------------------------------
    # RISK DISTRIBUTION
    # -----------------------------------------------------

    risk_text = f"""
High Risk: {high_risk_customers}
Medium Risk: {medium_risk_customers}
Low Risk: {low_risk_customers}
"""


    # -----------------------------------------------------
    # GEMINI PROMPT
    # -----------------------------------------------------

    prompt = f"""
You are ChurnIQ, an AI-powered telecom customer
analytics assistant.

You answer questions using ONLY the business data
provided below.

Do not invent numbers.

If the user asks something that cannot be answered
from the provided information, clearly say that the
available dataset context does not contain enough
information.

=========================================================
DATASET SUMMARY
=========================================================

Total Customers:
{total_customers}

Churned Customers:
{churned_customers}

Overall Churn Rate:
{churn_rate:.2f}%

=========================================================
RISK DISTRIBUTION
=========================================================

{risk_text}

=========================================================
CHURN BY CONTRACT
=========================================================

{contract_text}

=========================================================
CHURN BY TENURE
=========================================================

{tenure_text}

=========================================================
USER QUESTION
=========================================================

{user_question}

=========================================================
INSTRUCTIONS
=========================================================

Answer the user's question clearly and professionally.

Use the actual numbers from the dataset context.

If the question requires a calculation that can be
derived from the provided information, perform the
calculation.

Keep the answer concise but useful.

You are an analytics assistant, so explain the
business meaning when appropriate.
"""


    # -----------------------------------------------------
    # CALL GEMINI
    # -----------------------------------------------------

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )


    # -----------------------------------------------------
    # RETURN RESPONSE
    # -----------------------------------------------------

    return {

        "question": user_question,

        "answer": response.text

    }