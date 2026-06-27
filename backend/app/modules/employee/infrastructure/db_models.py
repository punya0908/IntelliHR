from sqlalchemy import String, Integer, Float, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.database import TimeStampedUUIDModel


class Employee(TimeStampedUUIDModel):
    """
    SQLAlchemy database model for Employee records.
    Inherits UUID primary keys and tracking timestamps from TimeStampedUUIDModel.
    Stores all tabular features necessary for offline and online ML calculations.
    """
    __tablename__ = "employees"

    employee_number: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)

    # Demographics
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    gender: Mapped[str] = mapped_column(String(50), nullable=False)
    marital_status: Mapped[str] = mapped_column(String(50), nullable=False)

    # Work Metrics
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    job_role: Mapped[str] = mapped_column(String(100), nullable=False)
    job_level: Mapped[int] = mapped_column(Integer, nullable=False)
    business_travel: Mapped[str] = mapped_column(String(50), nullable=False)
    distance_from_home: Mapped[int] = mapped_column(Integer, nullable=False)
    over_time: Mapped[str] = mapped_column(String(10), nullable=False)
    standard_hours: Mapped[int] = mapped_column(Integer, default=80, nullable=False)

    # Compensation & History
    monthly_income: Mapped[float] = mapped_column(Float, nullable=False)
    monthly_rate: Mapped[int] = mapped_column(Integer, nullable=False)
    hourly_rate: Mapped[int] = mapped_column(Integer, nullable=False)
    daily_rate: Mapped[int] = mapped_column(Integer, nullable=False)
    percent_salary_hike: Mapped[int] = mapped_column(Integer, nullable=False)
    num_companies_worked: Mapped[int] = mapped_column(Integer, nullable=False)
    stock_option_level: Mapped[int] = mapped_column(Integer, nullable=False)

    # Engagement & Performance
    job_involvement: Mapped[int] = mapped_column(Integer, nullable=False)
    job_satisfaction: Mapped[int] = mapped_column(Integer, nullable=False)
    environment_satisfaction: Mapped[int] = mapped_column(Integer, nullable=False)
    relationship_satisfaction: Mapped[int] = mapped_column(Integer, nullable=False)
    work_life_balance: Mapped[int] = mapped_column(Integer, nullable=False)
    performance_rating: Mapped[int] = mapped_column(Integer, nullable=False)

    # Education
    education: Mapped[int] = mapped_column(Integer, nullable=False)
    education_field: Mapped[str] = mapped_column(String(100), nullable=False)

    # Tenure
    total_working_years: Mapped[int] = mapped_column(Integer, nullable=False)
    training_times_last_year: Mapped[int] = mapped_column(Integer, nullable=False)
    years_at_company: Mapped[int] = mapped_column(Integer, nullable=False)
    years_in_current_role: Mapped[int] = mapped_column(Integer, nullable=False)
    years_since_last_promotion: Mapped[int] = mapped_column(Integer, nullable=False)
    years_with_curr_manager: Mapped[int] = mapped_column(Integer, nullable=False)

    # Soft Delete Support
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


# Register database event listeners
from app.modules.employee.infrastructure import listeners

