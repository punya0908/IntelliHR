import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class EmployeeFeaturesDomainModel(BaseModel):
    """
    Pure domain model representing processed machine learning features
    for a single employee in the feature store.
    Contains raw numeric metrics, encoded categories, and derived features.
    """
    id: Optional[uuid.UUID] = None
    employee_id: uuid.UUID = Field(..., description="Logical link to the corresponding employee record")
    
    # Preprocessed Numeric Columns (casted as floats to align with Scikit-learn standards)
    age: float
    distance_from_home: float
    monthly_income: float
    num_companies_worked: float
    percent_salary_hike: float
    performance_rating: float
    total_working_years: float
    training_times_last_year: float
    years_at_company: float
    years_in_current_role: float
    years_since_last_promotion: float
    years_with_curr_manager: float
    
    # Scale values
    job_level: float
    job_involvement: float
    job_satisfaction: float
    environment_satisfaction: float
    relationship_satisfaction: float
    work_life_balance: float
    education: float
    standard_hours: float
    stock_option_level: float
    
    # Encodings
    business_travel_encoded: float  # Ordinal mapping: Non-Travel=0, Travel_Rarely=1, Travel_Frequently=2
    gender_encoded: float           # Binary mapping: Female=0, Male=1, Other/Non-binary=0.5
    over_time_encoded: float        # Binary mapping: No=0, Yes=1
    
    # One-hot Encoded Categoricals (Marital Status)
    marital_status_single: float
    marital_status_married: float
    marital_status_divorced: float
    
    # One-hot Encoded Categoricals (Department)
    department_sales: float
    department_research_development: float
    department_human_resources: float
    
    # One-hot Encoded Categoricals (Education Field)
    education_field_life_sciences: float
    education_field_medical: float
    education_field_marketing: float
    education_field_technical_degree: float
    education_field_human_resources: float
    education_field_other: float
    
    # One-hot Encoded Categoricals (Job Role)
    job_role_sales_executive: float
    job_role_research_scientist: float
    job_role_laboratory_technician: float
    job_role_manufacturing_director: float
    job_role_healthcare_representative: float
    job_role_manager: float
    job_role_sales_representative: float
    job_role_research_director: float
    job_role_human_resources: float
    
    # Derived Features (Engineering ratio metrics to increase model accuracy)
    income_to_age_ratio: float
    tenure_to_age_ratio: float
    years_since_last_promotion_ratio: float
    income_per_working_year: float
    years_in_current_role_ratio: float
    years_with_curr_manager_ratio: float
    
    # Metadata
    feature_version: str = "1.0.0"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
