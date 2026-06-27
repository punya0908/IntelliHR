import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Employee, AttritionPrediction
from app.schemas import (
    RetrainResponseSchema,
    WatchlistResponseSchema,
    PredictionDetailResponseSchema,
    FeatureImportanceSchema,
    EdaInsightsResponseSchema
)
from app.ml import (
    train_model,
    predict_attrition,
    explain_local_attrition,
    get_feature_importances,
    get_saved_metrics
)
from app.security import RoleChecker

router = APIRouter(prefix="/analytics", tags=["Analytics & AI"])
admin_or_hr = RoleChecker(["ADMIN", "HR_MANAGER"])

@router.post("/retrain", response_model=RetrainResponseSchema)
def retrain_models(db: Session = Depends(get_db), claims: dict = Depends(admin_or_hr)):
    """
    Triggers model retraining using the database employees.
    Re-scores predictions for all active employees immediately.
    """
    try:
        model_name, metrics = train_model(db)
        
        # Recalculate and cache predictions for all active employees
        active_employees = db.query(Employee).filter(Employee.is_active == True).all()
        for emp in active_employees:
            prob = predict_attrition(emp)
            
            risk_level = "LOW"
            status_str = "STABLE"
            if prob >= 0.7:
                risk_level = "HIGH"
                status_str = "ACTION_REQUIRED"
            elif prob >= 0.4:
                risk_level = "MEDIUM"
                status_str = "WATCHLIST"
                
            pred = db.query(AttritionPrediction).filter(AttritionPrediction.employee_id == emp.id).first()
            if pred:
                pred.risk_score = prob
                pred.risk_level = risk_level
                pred.status = status_str
                pred.prediction_date = datetime.utcnow()
            else:
                pred = AttritionPrediction(
                    employee_id=emp.id,
                    risk_score=prob,
                    risk_level=risk_level,
                    status=status_str,
                    prediction_date=datetime.utcnow()
                )
                db.add(pred)
                
        db.commit()
        return {"champion_model": model_name, "metrics": metrics}
        
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err)
        )

@router.get("/watchlist", response_model=WatchlistResponseSchema)
def get_attrition_watchlist(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    claims: dict = Depends(admin_or_hr)
):
    """Returns active employees sorted by highest calculated attrition risk score."""
    results = (
        db.query(Employee, AttritionPrediction)
        .join(AttritionPrediction, Employee.id == AttritionPrediction.employee_id)
        .filter(Employee.is_active == True)
        .order_by(AttritionPrediction.risk_score.desc())
        .limit(limit)
        .all()
    )
    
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
        
    return {"total": len(data), "data": data}

@router.get("/prediction/{employee_id}", response_model=PredictionDetailResponseSchema)
def get_prediction_detail(
    employee_id: uuid.UUID,
    db: Session = Depends(get_db),
    claims: dict = Depends(admin_or_hr)
):
    """
    Returns prediction detail for a single employee.
    Generates prediction on-the-fly if missing.
    """
    # Fetch employee
    emp = db.query(Employee).filter(Employee.id == employee_id, Employee.is_active == True).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
        
    # Fetch prediction
    pred = db.query(AttritionPrediction).filter(AttritionPrediction.employee_id == employee_id).first()
    if not pred:
        # Calculate on-the-fly
        prob = predict_attrition(emp)
        risk_level = "LOW"
        status_str = "STABLE"
        if prob >= 0.7:
            risk_level = "HIGH"
            status_str = "ACTION_REQUIRED"
        elif prob >= 0.4:
            risk_level = "MEDIUM"
            status_str = "WATCHLIST"
            
        pred = AttritionPrediction(
            employee_id=employee_id,
            risk_score=prob,
            risk_level=risk_level,
            status=status_str,
            prediction_date=datetime.utcnow()
        )
        db.add(pred)
        db.commit()
        db.refresh(pred)
        
    # Heuristic local explanations
    baseline, shap = explain_local_attrition(emp)
    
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
        "baseline_value": baseline,
        "shap_values": shap
    }

@router.get("/importance", response_model=List[FeatureImportanceSchema])
def get_importance(claims: dict = Depends(admin_or_hr)):
    """Returns global feature importance rankings."""
    return get_feature_importances()

@router.get("/insights", response_model=EdaInsightsResponseSchema)
def get_insights(db: Session = Depends(get_db), claims: dict = Depends(admin_or_hr)):
    """Computes statistical aggregations to feed Recharts dashboard elements."""
    # 1. Department Attrition
    dept_results = (
        db.query(
            Employee.department,
            func.sum(func.cast(Employee.is_active == True, func.Integer)),
            func.sum(func.cast(Employee.is_active == False, func.Integer)),
            func.count(Employee.id)
        )
        .group_by(Employee.department)
        .all()
    )
    
    dept_data = []
    for dept, active, inactive, total in dept_results:
        active_count = int(active or 0)
        inactive_count = int(inactive or 0)
        total_count = int(total or 0)
        rate = inactive_count / max(total_count, 1)
        dept_data.append({
            "department": dept,
            "active": active_count,
            "terminated": inactive_count,
            "total": total_count,
            "attrition_rate": round(rate, 3)
        })

    # 2. Salary Distribution by Job Level
    salary_results = (
        db.query(
            Employee.job_level,
            func.avg(Employee.monthly_income),
            func.min(Employee.monthly_income),
            func.max(Employee.monthly_income)
        )
        .group_by(Employee.job_level)
        .order_by(Employee.job_level.asc())
        .all()
    )
    
    salary_data = []
    for level, avg_sal, min_sal, max_sal in salary_results:
        salary_data.append({
            "job_level": int(level),
            "avg_salary": round(float(avg_sal or 0), 2),
            "min_salary": float(min_sal or 0),
            "max_salary": float(max_sal or 0)
        })

    # 3. Age Distribution
    age_results = db.query(Employee.age, Employee.is_active).all()
    brackets = {
        "18-25": {"active": 0, "terminated": 0},
        "26-35": {"active": 0, "terminated": 0},
        "36-45": {"active": 0, "terminated": 0},
        "46-55": {"active": 0, "terminated": 0},
        "56+": {"active": 0, "terminated": 0}
    }
    
    for age, is_active in age_results:
        if age <= 25:
            bracket = "18-25"
        elif age <= 35:
            bracket = "26-35"
        elif age <= 45:
            bracket = "36-45"
        elif age <= 55:
            bracket = "46-55"
        else:
            bracket = "56+"
            
        if is_active:
            brackets[bracket]["active"] += 1
        else:
            brackets[bracket]["terminated"] += 1
            
    age_data = []
    for key, val in brackets.items():
        total = val["active"] + val["terminated"]
        age_data.append({
            "bracket": key,
            "active": val["active"],
            "terminated": val["terminated"],
            "total": total,
            "attrition_rate": round(val["terminated"] / max(total, 1), 3)
        })

    # 4. Overtime Analysis
    ot_results = (
        db.query(
            Employee.over_time,
            func.sum(func.cast(Employee.is_active == False, func.Integer)),
            func.count(Employee.id)
        )
        .group_by(Employee.over_time)
        .all()
    )
    
    ot_data = []
    for ot, inactive, total in ot_results:
        inactive_count = int(inactive or 0)
        total_count = int(total or 0)
        rate = inactive_count / max(total_count, 1)
        ot_data.append({
            "overtime": ot,
            "terminated": inactive_count,
            "total": total_count,
            "attrition_rate": round(rate, 3)
        })

    # 5. Core aggregates
    active_count = db.query(Employee).filter(Employee.is_active == True).count()
    terminated_count = db.query(Employee).filter(Employee.is_active == False).count()
    avg_satisfaction = db.query(func.avg(Employee.job_satisfaction)).filter(Employee.is_active == True).scalar() or 0.0
    avg_salary = db.query(func.avg(Employee.monthly_income)).filter(Employee.is_active == True).scalar() or 0.0
    
    high_risk_count = db.query(AttritionPrediction).filter(AttritionPrediction.risk_level == "HIGH").count()
    medium_risk_count = db.query(AttritionPrediction).filter(AttritionPrediction.risk_level == "MEDIUM").count()

    total_employees = active_count + terminated_count
    attrition_rate = terminated_count / max(total_employees, 1)

    return {
        "summary": {
            "active_employees": active_count,
            "terminated_employees": terminated_count,
            "avg_satisfaction": round(float(avg_satisfaction), 2),
            "avg_salary": round(float(avg_salary), 2),
            "high_risk_count": high_risk_count,
            "medium_risk_count": medium_risk_count,
            "attrition_rate": round(attrition_rate, 3)
        },
        "department_attrition": dept_data,
        "salary_distribution": salary_data,
        "age_distribution": age_data,
        "overtime_analysis": ot_data
    }
