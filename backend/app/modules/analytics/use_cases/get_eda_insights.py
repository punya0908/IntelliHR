import logging
from typing import Dict, List, Any
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session
from app.modules.employee.infrastructure.db_models import Employee
from app.modules.analytics.infrastructure.db_models import AttritionPrediction

logger = logging.getLogger("app.analytics.use_cases.eda")


class GetEdaInsightsUseCase:
    """
    Computes statistical aggregations from the Employee and AttritionPrediction
    tables to feed the dashboard chart widgets.
    """
    def __init__(self, session: Session):
        self.session = session

    def execute(self) -> Dict[str, Any]:
        logger.info("Computing EDA insights...")
        
        # 1. Department Attrition
        # Returns list of dicts: [{"department": "Sales", "active": 200, "terminated": 40, "total": 240, "attrition_rate": 0.16}]
        dept_stmt = (
            select(
                Employee.department,
                func.sum(func.cast(Employee.is_active == True, sa_int())),
                func.sum(func.cast(Employee.is_active == False, sa_int())),
                func.count(Employee.id)
            )
            .group_by(Employee.department)
        )
        
        # Helper for casting boolean to int across PostgreSQL and SQLite (tests)
        def sa_int():
            from sqlalchemy import Integer
            return Integer

        dept_results = self.session.execute(dept_stmt).all()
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
        # Returns list of dicts: [{"job_level": 1, "avg_salary": 2500, "min_salary": 1500, "max_salary": 4500}]
        salary_stmt = (
            select(
                Employee.job_level,
                func.avg(Employee.monthly_income),
                func.min(Employee.monthly_income),
                func.max(Employee.monthly_income)
            )
            .group_by(Employee.job_level)
            .order_by(Employee.job_level.asc())
        )
        salary_results = self.session.execute(salary_stmt).all()
        salary_data = []
        for level, avg_sal, min_sal, max_sal in salary_results:
            salary_data.append({
                "job_level": int(level),
                "avg_salary": round(float(avg_sal or 0), 2),
                "min_salary": float(min_sal or 0),
                "max_salary": float(max_sal or 0)
            })

        # 3. Age Distribution
        # Returns count per bracket split by status (active vs terminated)
        # Brackets: 18-25, 26-35, 36-45, 46-55, 56+
        age_stmt = select(Employee.age, Employee.is_active)
        age_results = self.session.execute(age_stmt).all()
        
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
        # Attrition rate for overtime Yes vs No
        ot_stmt = (
            select(
                Employee.over_time,
                func.sum(func.cast(Employee.is_active == False, sa_int())),
                func.count(Employee.id)
            )
            .group_by(Employee.over_time)
        )
        ot_results = self.session.execute(ot_stmt).all()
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
        active_count_stmt = select(func.count()).select_from(Employee).where(Employee.is_active == True)
        active_count = self.session.execute(active_count_stmt).scalar() or 0

        terminated_count_stmt = select(func.count()).select_from(Employee).where(Employee.is_active == False)
        terminated_count = self.session.execute(terminated_count_stmt).scalar() or 0

        avg_satisfaction_stmt = select(func.avg(Employee.job_satisfaction)).where(Employee.is_active == True)
        avg_satisfaction = self.session.execute(avg_satisfaction_stmt).scalar() or 0.0

        avg_salary_stmt = select(func.avg(Employee.monthly_income)).where(Employee.is_active == True)
        avg_salary = self.session.execute(avg_salary_stmt).scalar() or 0.0

        # Attrition predictions status counts
        high_risk_stmt = select(func.count()).select_from(AttritionPrediction).where(AttritionPrediction.risk_level == "HIGH")
        high_risk_count = self.session.execute(high_risk_stmt).scalar() or 0

        medium_risk_stmt = select(func.count()).select_from(AttritionPrediction).where(AttritionPrediction.risk_level == "MEDIUM")
        medium_risk_count = self.session.execute(medium_risk_stmt).scalar() or 0

        return {
            "summary": {
                "active_employees": active_count,
                "terminated_employees": terminated_count,
                "avg_satisfaction": round(float(avg_satisfaction), 2),
                "avg_salary": round(float(avg_salary), 2),
                "high_risk_count": high_risk_count,
                "medium_risk_count": medium_risk_count,
                "attrition_rate": round(terminated_count / max(active_count + terminated_count, 1), 3)
            },
            "department_attrition": dept_data,
            "salary_distribution": salary_data,
            "age_distribution": age_data,
            "overtime_analysis": ot_data
        }
