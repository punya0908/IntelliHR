from typing import List, Dict, Optional
from pydantic import BaseModel, Field


class ModelMetrics(BaseModel):
    """
    Validation metrics evaluating ML classifier performance on hold-out testing splits.
    """
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float


class ModelComparison(BaseModel):
    """
    Comparison reports summarizing challenger vs champion models.
    """
    champion_model: str
    metrics: List[ModelMetrics]


class FeatureImportanceItem(BaseModel):
    """
    Feature importance records (SHAP global average values).
    """
    feature: str
    importance: float


class PredictionResult(BaseModel):
    """
    Output payload representing a computed attrition prediction.
    """
    employee_id: str
    risk_score: float
    risk_level: str  # LOW, MEDIUM, HIGH
    status: str      # STABLE, WATCHLIST, ACTION_REQUIRED
    model_version: str
    baseline_value: float
    shap_values: Dict[str, float]
