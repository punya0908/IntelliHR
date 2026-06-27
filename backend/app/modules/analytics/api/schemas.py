import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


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
