import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, EmailStr, Field

# --- AUTH SCHEMAS ---

class LoginPayload(BaseModel):
    email: EmailStr
    password: str

class UserRegisterPayload(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: str = "HR_MANAGER"

class TokenSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserClaimsResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    first_name: str
    last_name: str
    role: str


# --- EMPLOYEE SCHEMAS ---

class EmployeeBaseSchema(BaseModel):
    employee_number: int
    first_name: str
    last_name: str
    email: EmailStr
    age: int
    gender: str
    marital_status: str
    department: str
    job_role: str
    job_level: int
    business_travel: str
    distance_from_home: int
    over_time: str
    standard_hours: int = 80
    monthly_income: float
    monthly_rate: int
    hourly_rate: int
    daily_rate: int
    percent_salary_hike: int
    num_companies_worked: int
    stock_option_level: int
    job_involvement: int
    job_satisfaction: int
    environment_satisfaction: int
    relationship_satisfaction: int
    work_life_balance: int
    performance_rating: int
    education: int
    education_field: str
    total_working_years: int
    training_times_last_year: int
    years_at_company: int
    years_in_current_role: int
    years_since_last_promotion: int
    years_with_curr_manager: int

class EmployeeCreateSchema(EmployeeBaseSchema):
    pass

class EmployeeUpdateSchema(EmployeeBaseSchema):
    pass

class EmployeeResponseSchema(EmployeeBaseSchema):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    is_active: bool

class PaginatedEmployeeResponseSchema(BaseModel):
    total: int
    skip: int
    limit: int
    data: List[EmployeeResponseSchema]

class ImportResponseSchema(BaseModel):
    success_count: int
    errors: List[Dict[str, Any]]


# --- ANALYTICS & ML SCHEMAS ---

class ModelMetricsSchema(BaseModel):
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float

class RetrainResponseSchema(BaseModel):
    champion_model: str
    metrics: List[ModelMetricsSchema]

class WatchlistEmployeeSchema(BaseModel):
    id: uuid.UUID
    employee_number: int
    first_name: str
    last_name: str
    email: str
    department: str
    job_role: str
    monthly_income: float
    risk_score: float
    risk_level: str
    status: str
    prediction_date: datetime

class WatchlistResponseSchema(BaseModel):
    total: int
    data: List[WatchlistEmployeeSchema]

class FeatureImportanceSchema(BaseModel):
    feature: str
    importance: float

class PredictionDetailResponseSchema(BaseModel):
    id: uuid.UUID
    employee_id: uuid.UUID
    first_name: str
    last_name: str
    department: str
    job_role: str
    risk_score: float
    risk_level: str
    status: str
    model_version: str
    prediction_date: datetime
    baseline_value: float
    shap_values: Dict[str, float]

class SummaryStatsSchema(BaseModel):
    active_employees: int
    terminated_employees: int
    avg_satisfaction: float
    avg_salary: float
    high_risk_count: int
    medium_risk_count: int
    attrition_rate: float

class DeptAttritionSchema(BaseModel):
    department: str
    active: int
    terminated: int
    total: int
    attrition_rate: float

class SalaryLevelSchema(BaseModel):
    job_level: int
    avg_salary: float
    min_salary: float
    max_salary: float

class AgeDistSchema(BaseModel):
    bracket: str
    active: int
    terminated: int
    total: int
    attrition_rate: float

class OvertimeAttrSchema(BaseModel):
    overtime: str
    terminated: int
    total: int
    attrition_rate: float

class EdaInsightsResponseSchema(BaseModel):
    summary: SummaryStatsSchema
    department_attrition: List[DeptAttritionSchema]
    salary_distribution: List[SalaryLevelSchema]
    age_distribution: List[AgeDistSchema]
    overtime_analysis: List[OvertimeAttrSchema]
