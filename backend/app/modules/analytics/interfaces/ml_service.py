import uuid
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Any
from app.modules.analytics.domain.ml_models import ModelMetrics, FeatureImportanceItem


class IMlService(ABC):
    """
    Interface definition for Machine Learning operations: training,
    inference, and SHAP explainability.
    Decoupled from specific ML frameworks (e.g. Scikit-learn, XGBoost).
    """

    @abstractmethod
    def train_and_select_champion(self, X: Any, y: Any) -> Tuple[str, List[ModelMetrics]]:
        """
        Trains challenger classifiers (Logistic Regression, Decision Tree,
        Random Forest, XGBoost, LightGBM), compares their ROC-AUC scores,
        selects the best model, runs final fitting on full dataset,
        serializes the model & SHAP explainer to the registry, and returns metrics.
        """
        pass

    @abstractmethod
    def predict_attrition(self, features: Dict[str, float]) -> float:
        """
        Loads champion model and returns attrition probability (0.0 to 1.0).
        """
        pass

    @abstractmethod
    def explain_local_attrition(self, features: Dict[str, float]) -> Tuple[float, Dict[str, float]]:
        """
        Generates local SHAP contribution values for an individual features record.
        Returns a tuple: (baseline_explainer_value, dictionary_of_feature_shap_contributions).
        """
        pass

    @abstractmethod
    def get_global_importance(self) -> List[FeatureImportanceItem]:
        """
        Loads the active SHAP explainer model and returns the global average feature importances.
        """
        pass
