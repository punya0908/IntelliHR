import uuid
import logging
from datetime import datetime
from typing import Dict, List, Tuple
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from app.modules.analytics.interfaces.repositories import IFeatureStoreRepository
from app.modules.analytics.interfaces.ml_service import IMlService
from app.modules.analytics.infrastructure.db_models import AttritionPrediction, PredictionExplanation

logger = logging.getLogger("app.analytics.use_cases.predict")


class PredictAttritionUseCase:
    """
    Computes attrition risk and SHAP explainability for an employee.
    Saves predictions and feature contributions to the database.
    """
    def __init__(
        self,
        session: Session,
        feature_repo: IFeatureStoreRepository,
        ml_service: IMlService
    ):
        self.session = session
        self.feature_repo = feature_repo
        self.ml_service = ml_service

    def execute(self, employee_id: uuid.UUID) -> dict:
        """
        Executes prediction for a single employee UUID.
        """
        features = self.feature_repo.get_by_employee_id(employee_id)
        if not features:
            raise ValueError(f"Features for employee ID {employee_id} not found in Feature Store.")

        feat_dict = features.model_dump()
        return self.execute_with_features(employee_id, feat_dict)

    def execute_with_features(self, employee_id: uuid.UUID, features_dict: dict) -> dict:
        """
        Computes prediction directly using a loaded feature dictionary.
        """
        # Run inference
        prob = self.ml_service.predict_attrition(features_dict)
        base_val, shap_vals = self.ml_service.explain_local_attrition(features_dict)

        # Map risk categories
        if prob < 0.35:
            risk_level = "LOW"
            status = "STABLE"
        elif prob < 0.70:
            risk_level = "MEDIUM"
            status = "WATCHLIST"
        else:
            risk_level = "HIGH"
            status = "ACTION_REQUIRED"

        # Check if a prediction already exists for this employee
        stmt = select(AttritionPrediction).where(AttritionPrediction.employee_id == employee_id)
        db_prediction = self.session.execute(stmt).scalar_one_or_none()

        if db_prediction:
            # Update prediction
            db_prediction.risk_score = prob
            db_prediction.risk_level = risk_level
            db_prediction.status = status
            db_prediction.model_version = "1.0.0"
            db_prediction.prediction_date = datetime.utcnow()
            
            # Update explanation
            if db_prediction.explanation:
                db_prediction.explanation.feature_importances = shap_vals
                db_prediction.explanation.baseline_value = base_val
            else:
                db_prediction.explanation = PredictionExplanation(
                    feature_importances=shap_vals,
                    baseline_value=base_val
                )
        else:
            # Create prediction
            db_prediction = AttritionPrediction(
                employee_id=employee_id,
                risk_score=prob,
                risk_level=risk_level,
                status=status,
                model_version="1.0.0"
            )
            self.session.add(db_prediction)
            self.session.flush()  # get ID
            
            db_explanation = PredictionExplanation(
                prediction_id=db_prediction.id,
                feature_importances=shap_vals,
                baseline_value=base_val
            )
            self.session.add(db_explanation)

        self.session.commit()
        
        return {
            "employee_id": str(employee_id),
            "risk_score": prob,
            "risk_level": risk_level,
            "status": status,
            "model_version": "1.0.0",
            "baseline_value": base_val,
            "shap_values": shap_vals
        }

    def execute_batch(self) -> int:
        """
        Executes prediction for all active features records.
        """
        # Load all feature records from database
        from app.modules.analytics.infrastructure.db_models import EmployeeFeatures
        stmt = select(EmployeeFeatures)
        features_list = self.session.execute(stmt).scalars().all()
        
        count = 0
        for feat in features_list:
            feat_dict = {col.name: getattr(feat, col.name) for col in feat.__table__.columns}
            # Remove system/primary keys
            feat_dict.pop("id", None)
            feat_dict.pop("created_at", None)
            feat_dict.pop("updated_at", None)
            
            self.execute_with_features(feat.employee_id, feat_dict)
            count += 1

        return count
