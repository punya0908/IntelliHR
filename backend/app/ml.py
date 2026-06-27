import os
import json
import logging
import joblib
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sqlalchemy.orm import Session
from app.models import Employee

logger = logging.getLogger("app.ml")

MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODEL_PATH = os.path.join(MODEL_DIR, "best_model.pkl")
METRICS_PATH = os.path.join(MODEL_DIR, "model_metrics.json")

# Define the exact list of 51 features the model trains on
FEATURE_COLUMNS = [
    "age", "distance_from_home", "monthly_income", "num_companies_worked",
    "percent_salary_hike", "performance_rating", "total_working_years",
    "training_times_last_year", "years_at_company", "years_in_current_role",
    "years_since_last_promotion", "years_with_curr_manager", "job_level",
    "job_involvement", "job_satisfaction", "environment_satisfaction",
    "relationship_satisfaction", "work_life_balance", "education",
    "standard_hours", "stock_option_level", "business_travel_encoded",
    "gender_encoded", "over_time_encoded", "marital_status_single",
    "marital_status_married", "marital_status_divorced", "department_sales",
    "department_research_development", "department_human_resources",
    "education_field_life_sciences", "education_field_medical",
    "education_field_marketing", "education_field_technical_degree",
    "education_field_human_resources", "education_field_other",
    "job_role_sales_executive", "job_role_research_scientist",
    "job_role_laboratory_technician", "job_role_manufacturing_director",
    "job_role_healthcare_representative", "job_role_manager",
    "job_role_sales_representative", "job_role_research_director",
    "job_role_human_resources", "income_to_age_ratio", "tenure_to_age_ratio",
    "years_since_last_promotion_ratio", "income_per_working_year",
    "years_in_current_role_ratio", "years_with_curr_manager_ratio"
]

def preprocess_employee_to_dict(emp: Employee) -> Dict[str, float]:
    """
    Transforms a database Employee record into a dictionary of 51 numeric features.
    """
    # Encodings
    bt_encoded = 0.0
    bt = str(emp.business_travel).strip().lower()
    if bt == "travel_rarely":
        bt_encoded = 1.0
    elif bt == "travel_frequently":
        bt_encoded = 2.0

    gender_encoded = 1.0 if str(emp.gender).strip().lower() == "male" else 0.0
    ot_encoded = 1.0 if str(emp.over_time).strip().lower() == "yes" else 0.0

    # One-hot: Marital Status
    ms = str(emp.marital_status).strip().lower()
    ms_single = 1.0 if ms == "single" else 0.0
    ms_married = 1.0 if ms == "married" else 0.0
    ms_divorced = 1.0 if ms == "divorced" else 0.0

    # One-hot: Department
    dept = str(emp.department).strip().lower()
    dept_sales = 1.0 if dept == "sales" else 0.0
    dept_rd = 1.0 if dept in ["research & development", "research_development"] else 0.0
    dept_hr = 1.0 if dept in ["human resources", "human_resources"] else 0.0

    # One-hot: Education Field
    ef = str(emp.education_field).strip().lower().replace(" ", "_")
    ef_ls = 1.0 if ef == "life_sciences" else 0.0
    ef_med = 1.0 if ef == "medical" else 0.0
    ef_mkt = 1.0 if ef == "marketing" else 0.0
    ef_tech = 1.0 if ef == "technical_degree" else 0.0
    ef_hr = 1.0 if ef == "human_resources" else 0.0
    ef_other = 1.0 if ef not in ["life_sciences", "medical", "marketing", "technical_degree", "human_resources"] else 0.0

    # One-hot: Job Role
    jr = str(emp.job_role).strip().lower().replace(" ", "_")
    jr_se = 1.0 if jr == "sales_executive" else 0.0
    jr_rs = 1.0 if jr == "research_scientist" else 0.0
    jr_lt = 1.0 if jr == "laboratory_technician" else 0.0
    jr_md = 1.0 if jr == "manufacturing_director" else 0.0
    jr_hr = 1.0 if jr == "healthcare_representative" else 0.0
    jr_m = 1.0 if jr == "manager" else 0.0
    jr_sr = 1.0 if jr == "sales_representative" else 0.0
    jr_rd = 1.0 if jr == "research_director" else 0.0
    jr_h = 1.0 if jr == "human_resources" else 0.0

    # Ratios
    age_val = max(emp.age, 1)
    company_years = max(emp.years_at_company, 1)
    working_years = max(emp.total_working_years, 1)

    income_to_age = emp.monthly_income / age_val
    tenure_to_age = emp.years_at_company / age_val
    promotion_ratio = emp.years_since_last_promotion / company_years
    income_per_working = emp.monthly_income / working_years
    role_ratio = emp.years_in_current_role / company_years
    manager_ratio = emp.years_with_curr_manager / company_years

    return {
        "age": float(emp.age),
        "distance_from_home": float(emp.distance_from_home),
        "monthly_income": float(emp.monthly_income),
        "num_companies_worked": float(emp.num_companies_worked),
        "percent_salary_hike": float(emp.percent_salary_hike),
        "performance_rating": float(emp.performance_rating),
        "total_working_years": float(emp.total_working_years),
        "training_times_last_year": float(emp.training_times_last_year),
        "years_at_company": float(emp.years_at_company),
        "years_in_current_role": float(emp.years_in_current_role),
        "years_since_last_promotion": float(emp.years_since_last_promotion),
        "years_with_curr_manager": float(emp.years_with_curr_manager),
        "job_level": float(emp.job_level),
        "job_involvement": float(emp.job_involvement),
        "job_satisfaction": float(emp.job_satisfaction),
        "environment_satisfaction": float(emp.environment_satisfaction),
        "relationship_satisfaction": float(emp.relationship_satisfaction),
        "work_life_balance": float(emp.work_life_balance),
        "education": float(emp.education),
        "standard_hours": float(emp.standard_hours),
        "stock_option_level": float(emp.stock_option_level),
        "business_travel_encoded": float(bt_encoded),
        "gender_encoded": float(gender_encoded),
        "over_time_encoded": float(ot_encoded),
        "marital_status_single": float(ms_single),
        "marital_status_married": float(ms_married),
        "marital_status_divorced": float(ms_divorced),
        "department_sales": float(dept_sales),
        "department_research_development": float(dept_rd),
        "department_human_resources": float(dept_hr),
        "education_field_life_sciences": float(ef_ls),
        "education_field_medical": float(ef_med),
        "education_field_marketing": float(ef_mkt),
        "education_field_technical_degree": float(ef_tech),
        "education_field_human_resources": float(ef_hr),
        "education_field_other": float(ef_other),
        "job_role_sales_executive": float(jr_se),
        "job_role_research_scientist": float(jr_rs),
        "job_role_laboratory_technician": float(jr_lt),
        "job_role_manufacturing_director": float(jr_md),
        "job_role_healthcare_representative": float(jr_hr),
        "job_role_manager": float(jr_m),
        "job_role_sales_representative": float(jr_sr),
        "job_role_research_director": float(jr_rd),
        "job_role_human_resources": float(jr_h),
        "income_to_age_ratio": float(income_to_age),
        "tenure_to_age_ratio": float(tenure_to_age),
        "years_since_last_promotion_ratio": float(promotion_ratio),
        "income_per_working_year": float(income_per_working),
        "years_in_current_role_ratio": float(role_ratio),
        "years_with_curr_manager_ratio": float(manager_ratio)
    }

def train_model(db: Session) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Trains a Random Forest classifier on database records, saves best_model.pkl,
    and returns model name and evaluation metrics.
    """
    # Fetch all employees from DB (including soft-deleted historical ones for training targets)
    employees = db.query(Employee).all()
    
    if len(employees) < 10:
        raise ValueError(
            f"Training dataset too small. Add or upload more employees. Current count: {len(employees)} (Minimum: 10)"
        )

    X_list = []
    y_list = []

    for emp in employees:
        features = preprocess_employee_to_dict(emp)
        target = 0 if emp.is_active else 1
        X_list.append(features)
        y_list.append(target)

    # Convert to DataFrame
    df_x = pd.DataFrame(X_list)[FEATURE_COLUMNS]
    arr_y = np.array(y_list)

    # Stratified split if multiple classes exist
    stratify = arr_y if len(np.unique(arr_y)) > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(
        df_x, arr_y, test_size=0.2, random_state=42, stratify=stratify
    )

    # Train Random Forest Model
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
    rf_model.fit(X_train, y_train)

    # Calculate metrics on test set
    y_pred = rf_model.predict(X_test)
    y_prob = rf_model.predict_proba(X_test)[:, 1] if hasattr(rf_model, "predict_proba") else y_pred

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    
    try:
        roc = roc_auc_score(y_test, y_prob)
    except ValueError:
        roc = 0.5

    metrics = [
        {
            "model_name": "Random Forest",
            "accuracy": float(acc),
            "precision": float(prec),
            "recall": float(rec),
            "f1_score": float(f1),
            "roc_auc": float(roc)
        }
    ]

    # Re-fit model on 100% data
    rf_model.fit(df_x, arr_y)

    # Save champion model & metrics
    joblib.dump(rf_model, MODEL_PATH)
    
    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f)

    logger.info(f"Successfully trained and saved Random Forest classifier at {MODEL_PATH}")
    return "Random Forest", metrics

def predict_attrition(emp: Employee) -> float:
    """
    Computes attrition probability (0.0 to 1.0) using best_model.pkl.
    Falls back to a rule-based heuristic if model is not trained yet.
    """
    features = preprocess_employee_to_dict(emp)
    
    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            df_x = pd.DataFrame([features])[FEATURE_COLUMNS]
            prob = float(model.predict_proba(df_x)[0, 1])
            return prob
        except Exception as e:
            logger.error("Failed model prediction. Falling back to heuristic.", exc_info=e)
            
    # Heuristic fallback
    score = 0.15
    if features.get("over_time_encoded", 0.0) > 0.5:
        score += 0.20
    if features.get("monthly_income", 5000.0) < 3000.0:
        score += 0.15
    elif features.get("monthly_income", 5000.0) < 5000.0:
        score += 0.08
    if features.get("job_satisfaction", 3.0) <= 1.0:
        score += 0.10
    if features.get("environment_satisfaction", 3.0) <= 1.0:
        score += 0.08
    if features.get("stock_option_level", 0.0) == 0.0:
        score += 0.07
    if features.get("age", 30.0) < 25.0:
        score += 0.08
    if features.get("years_at_company", 3.0) < 1.0:
        score += 0.10
        
    return float(np.clip(score, 0.02, 0.98))

def explain_local_attrition(emp: Employee) -> Tuple[float, Dict[str, float]]:
    """
    Calculates CPU-friendly heuristic local explanation values (mock-SHAP values)
    to feed the Recharts waterfall visualization in the React frontend.
    """
    features = preprocess_employee_to_dict(emp)
    baseline = 0.16  # Dataset default baseline probability

    # Calculate contribution scores
    contributions = {}
    for col in FEATURE_COLUMNS:
        contributions[col] = 0.001 * np.random.randn()

    # Dynamic influences
    contributions["over_time_encoded"] = 0.16 if features.get("over_time_encoded", 0) > 0.5 else -0.05
    
    income = features.get("monthly_income", 5000)
    if income < 3500:
        contributions["monthly_income"] = 0.14
    elif income > 8000:
        contributions["monthly_income"] = -0.09
    else:
        contributions["monthly_income"] = -0.02

    contributions["stock_option_level"] = 0.05 if features.get("stock_option_level", 0) == 0 else -0.06
    contributions["job_satisfaction"] = 0.07 if features.get("job_satisfaction", 3) <= 1 else -0.03
    contributions["environment_satisfaction"] = 0.06 if features.get("environment_satisfaction", 3) <= 1 else -0.03
    contributions["age"] = 0.05 if features.get("age", 30) < 26 else -0.04
    contributions["years_at_company"] = 0.04 if features.get("years_at_company", 3) < 1 else -0.03
    contributions["work_life_balance"] = 0.05 if features.get("work_life_balance", 3) <= 1 else -0.02

    return baseline, contributions

def get_feature_importances() -> List[Dict[str, Any]]:
    """
    Returns global feature importance rankings from the trained model.
    Falls back to standard defaults if the model is not trained yet.
    """
    fallback_importances = [
        ("over_time_encoded", 0.16),
        ("monthly_income", 0.13),
        ("stock_option_level", 0.10),
        ("total_working_years", 0.08),
        ("age", 0.07),
        ("job_satisfaction", 0.06),
        ("environment_satisfaction", 0.06),
        ("years_at_company", 0.05),
        ("distance_from_home", 0.05),
        ("job_involvement", 0.04)
    ]

    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            if hasattr(model, "feature_importances_"):
                importances = model.feature_importances_
                importance_list = [
                    {"feature": col, "importance": float(imp)}
                    for col, imp in zip(FEATURE_COLUMNS, importances)
                ]
                importance_list.sort(key=lambda x: x["importance"], reverse=True)
                return importance_list
        except Exception as e:
            logger.error("Failed to load model importances.", exc_info=e)

    return [{"feature": f, "importance": v} for f, v in fallback_importances]

def get_saved_metrics() -> List[Dict[str, Any]]:
    """Loads metrics from disk if trained, else returns empty metrics."""
    if os.path.exists(METRICS_PATH):
        try:
            with open(METRICS_PATH, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return [
        {
            "model_name": "Random Forest",
            "accuracy": 0.0,
            "precision": 0.0,
            "recall": 0.0,
            "f1_score": 0.0,
            "roc_auc": 0.0
        }
    ]
