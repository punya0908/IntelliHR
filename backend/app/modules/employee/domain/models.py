import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr


class EmployeeDomainModel(BaseModel):
    """
    Pure domain model representing an Employee record in the system.
    This model aligns with Clean Architecture and is decoupled from SQLAlchemy.
    It contains all demographic, work history, and performance metrics required 
    for attrition prediction using the IBM HR Analytics dataset.
    """
    id: Optional[uuid.UUID] = None
    employee_number: int = Field(..., description="Unique enterprise identification number")
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr = Field(..., description="Corporate email address")
    
    # Demographics
    age: int = Field(..., ge=18, le=100)
    gender: str = Field(..., pattern="^(Male|Female|Non-binary|Prefer not to say)$")
    marital_status: str = Field(..., pattern="^(Single|Married|Divorced)$")
    
    # Work Metrics
    department: str = Field(..., min_length=1, max_length=100)
    job_role: str = Field(..., min_length=1, max_length=100)
    job_level: int = Field(..., ge=1, le=5)
    business_travel: str = Field(..., pattern="^(Travel_Rarely|Travel_Frequently|Non-Travel)$")
    distance_from_home: int = Field(..., ge=0)
    over_time: str = Field(..., pattern="^(Yes|No)$")
    standard_hours: int = Field(80, ge=0)
    
    # Compensation & History
    monthly_income: float = Field(..., ge=0)
    monthly_rate: int = Field(..., ge=0)
    hourly_rate: int = Field(..., ge=0)
    daily_rate: int = Field(..., ge=0)
    percent_salary_hike: int = Field(..., ge=0)
    num_companies_worked: int = Field(..., ge=0)
    stock_option_level: int = Field(..., ge=0, le=3)
    
    # Engagement & Performance
    job_involvement: int = Field(..., ge=1, le=4, description="1=Low, 2=Medium, 3=High, 4=Very High")
    job_satisfaction: int = Field(..., ge=1, le=4, description="1=Low, 2=Medium, 3=High, 4=Very High")
    environment_satisfaction: int = Field(..., ge=1, le=4, description="1=Low, 2=Medium, 3=High, 4=Very High")
    relationship_satisfaction: int = Field(..., ge=1, le=4, description="1=Low, 2=Medium, 3=High, 4=Very High")
    work_life_balance: int = Field(..., ge=1, le=4, description="1=Bad, 2=Good, 3=Better, 4=Best")
    performance_rating: int = Field(..., ge=1, le=4, description="1=Low, 2=Good, 3=Excellent, 4=Outstanding")
    
    # Education
    education: int = Field(..., ge=1, le=5, description="1=Below College, 2=College, 3=Bachelor, 4=Master, 5=Doctor")
    education_field: str = Field(..., min_length=1, max_length=100)
    
    # Tenure
    total_working_years: int = Field(..., ge=0)
    training_times_last_year: int = Field(..., ge=0)
    years_at_company: int = Field(..., ge=0)
    years_in_current_role: int = Field(..., ge=0)
    years_since_last_promotion: int = Field(..., ge=0)
    years_with_curr_manager: int = Field(..., ge=0)
    
    # Infrastructure management
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
