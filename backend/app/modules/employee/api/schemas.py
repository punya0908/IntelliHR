import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr


class EmployeeBaseSchema(BaseModel):
    """
    Shared fields for request validation schemas.
    """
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
    job_involvement: int = Field(..., ge=1, le=4)
    job_satisfaction: int = Field(..., ge=1, le=4)
    environment_satisfaction: int = Field(..., ge=1, le=4)
    relationship_satisfaction: int = Field(..., ge=1, le=4)
    work_life_balance: int = Field(..., ge=1, le=4)
    performance_rating: int = Field(..., ge=1, le=4)
    
    # Education
    education: int = Field(..., ge=1, le=5)
    education_field: str = Field(..., min_length=1, max_length=100)
    
    # Tenure
    total_working_years: int = Field(..., ge=0)
    training_times_last_year: int = Field(..., ge=0)
    years_at_company: int = Field(..., ge=0)
    years_in_current_role: int = Field(..., ge=0)
    years_since_last_promotion: int = Field(..., ge=0)
    years_with_curr_manager: int = Field(..., ge=0)


class EmployeeCreateSchema(EmployeeBaseSchema):
    """
    Schema for creating a new employee.
    """
    pass


class EmployeeUpdateSchema(EmployeeBaseSchema):
    """
    Schema for updating an employee's details.
    """
    pass


class EmployeeResponseSchema(EmployeeBaseSchema):
    """
    Output payload representing an Employee.
    Includes database-managed identifiers and timestamps.
    """
    id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PaginatedEmployeeResponseSchema(BaseModel):
    """
    Standard envelope for listing query structures.
    """
    total: int
    skip: int
    limit: int
    data: List[EmployeeResponseSchema]


class ImportResponseSchema(BaseModel):
    """
    Response returned after bulk CSV uploading is processed.
    """
    success_count: int
    errors: List[Dict[str, Any]] = Field(
        default=[],
        description="List of row indexes and error details for failed items"
    )
