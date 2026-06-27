import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.employee.infrastructure.repositories_impl import SQLAlchemyEmployeeRepository
from app.modules.employee.infrastructure.db_models import Employee
from app.modules.analytics.infrastructure.repositories_impl import SQLAlchemyFeatureStoreRepository
from app.modules.analytics.infrastructure.ml_service_impl import LocalRegistryMlService
from app.modules.analytics.infrastructure.db_models import AttritionPrediction, PredictionExplanation
from app.modules.analytics.use_cases.train_models import TrainModelsUseCase
from app.modules.analytics.use_cases.predict_attrition import PredictAttritionUseCase
from app.modules.analytics.use_cases.get_eda_insights import GetEdaInsightsUseCase
from app.modules.analytics.api.schemas import (
    RetrainResponseSchema,
    WatchlistResponseSchema,
    PredictionDetailResponseSchema,
    FeatureImportanceSchema,
    EdaInsightsResponseSchema
)
from app.core.security import RoleChecker, get_current_user_claims

router = APIRouter(prefix="/analytics", tags=["Analytics & AI"])

# Role guards
admin_or_hr = RoleChecker(["ADMIN", "HR_MANAGER"])


def get_employee_repo(db: Session = Depends(get_db)) -> SQLAlchemyEmployeeRepository:
    return SQLAlchemyEmployeeRepository(db)


def get_feature_repo(db: Session = Depends(get_db)) -> SQLAlchemyFeatureStoreRepository:
    return SQLAlchemyFeatureStoreRepository(db)


def get_ml_service() -> LocalRegistryMlService:
    return LocalRegistryMlService()


@router.post("/retrain", response_model=RetrainResponseSchema, status_code=status.HTTP_200_OK)
def retrain_models(
    db: Session = Depends(get_db),
    emp_repo: SQLAlchemyEmployeeRepository = Depends(get_employee_repo),
    feat_repo: SQLAlchemyFeatureStoreRepository = Depends(get_feature_repo),
    ml_service: LocalRegistryMlService = Depends(get_ml_service),
    claims: dict = Depends(admin_or_hr)
):
    """
    Triggers model training over current active and historical employee parameters.
    Fires Challenger vs Champion validation comparison and registers the champion model.
    """
    try:
        use_case = TrainModelsUseCase(emp_repo, feat_repo, ml_service)
        champion_name, metrics = use_case.execute()
        
        # Immediately rerun predictions for all active employees using the new champion
        predict_use_case = PredictAttritionUseCase(db, feat_repo, ml_service)
        predict_use_case.execute_batch()

        return {
            "champion_model": champion_name,
            "metrics": metrics
        }
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err)
        )


@router.get("/watchlist", response_model=WatchlistResponseSchema, status_code=status.HTTP_200_OK)
def get_attrition_watchlist(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    claims: dict = Depends(admin_or_hr)
):
    """
    Returns list of active employees ordered by highest calculated attrition risk score.
    """
    # Join AttritionPrediction with Employee records
    stmt = (
        select(Employee, AttritionPrediction)
        .join(AttritionPrediction, Employee.id == AttritionPrediction.employee_id)
        .where(Employee.is_active == True)
        .order_by(desc(AttritionPrediction.risk_score))
        .limit(limit)
    )
    results = db.execute(stmt).all()
    
    data = []
    for emp, pred in results:
        data.append({
            "id": emp.id,
            "employee_number": emp.employee_number,
            "first_name": emp.first_name,
            "last_name": emp.last_name,
            "email": emp.email,
            "department": emp.department,
            "job_role": emp.job_role,
            "monthly_income": emp.monthly_income,
            "risk_score": pred.risk_score,
            "risk_level": pred.risk_level,
            "status": pred.status,
            "prediction_date": pred.prediction_date
        })

    return {
        "total": len(data),
        "data": data
    }


@router.get("/prediction/{employee_id}", response_model=PredictionDetailResponseSchema, status_code=status.HTTP_200_OK)
def get_prediction_detail(
    employee_id: uuid.UUID,
    db: Session = Depends(get_db),
    claims: dict = Depends(admin_or_hr)
):
    """
    Returns details for a single employee's prediction record alongside its SHAP explainability metrics.
    """
    # Fetch prediction
    pred_stmt = select(AttritionPrediction).where(AttritionPrediction.employee_id == employee_id)
    pred = db.execute(pred_stmt).scalar_one_or_none()
    
    if not pred:
        # Generate prediction on-the-fly if missing
        try:
            feat_repo = SQLAlchemyFeatureStoreRepository(db)
            ml_service = LocalRegistryMlService()
            use_case = PredictAttritionUseCase(db, feat_repo, ml_service)
            use_case.execute(employee_id)
            pred = db.execute(pred_stmt).scalar_one_or_none()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Prediction records for Employee {employee_id} could not be resolved."
            )

    # Fetch employee
    emp_stmt = select(Employee).where(Employee.id == employee_id)
    emp = db.execute(emp_stmt).scalar_one_or_none()

    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    # Fetch explanation
    explanation = pred.explanation
    shap_vals = explanation.feature_importances if explanation else {}
    base_val = explanation.baseline_value if explanation else 0.16

    return {
        "id": pred.id,
        "employee_id": pred.employee_id,
        "first_name": emp.first_name,
        "last_name": emp.last_name,
        "department": emp.department,
        "job_role": emp.job_role,
        "risk_score": pred.risk_score,
        "risk_level": pred.risk_level,
        "status": pred.status,
        "model_version": pred.model_version,
        "prediction_date": pred.prediction_date,
        "baseline_value": base_val,
        "shap_values": shap_vals
    }


@router.get("/insights", response_model=EdaInsightsResponseSchema, status_code=status.HTTP_200_OK)
def get_insights(
    db: Session = Depends(get_db),
    claims: dict = Depends(admin_or_hr)
):
    """
    Returns aggregated metrics evaluating department, salary, age, and overtime features.
    """
    use_case = GetEdaInsightsUseCase(db)
    return use_case.execute()


@router.get("/importance", response_model=List[FeatureImportanceSchema], status_code=status.HTTP_200_OK)
def get_global_importance(
    ml_service: LocalRegistryMlService = Depends(get_ml_service),
    claims: dict = Depends(admin_or_hr)
):
    """
    Returns global SHAP average feature importances ranking the top predictive features.
    """
    return ml_service.get_global_importance()
