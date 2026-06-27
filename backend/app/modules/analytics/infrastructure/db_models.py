import uuid
from datetime import datetime
from sqlalchemy import String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import TimeStampedUUIDModel, Base


class EmployeeFeatures(TimeStampedUUIDModel):
    """
    SQLAlchemy database model for EmployeeFeatures.
    Represents the physical Feature Store.
    Stores numericalized, ML-ready records with schema versioning.
    """
    __tablename__ = "employee_features"

    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, index=True, nullable=False)
    
    # Preprocessed Numeric Columns
    age: Mapped[float] = mapped_column(Float, nullable=False)
    distance_from_home: Mapped[float] = mapped_column(Float, nullable=False)
    monthly_income: Mapped[float] = mapped_column(Float, nullable=False)
    num_companies_worked: Mapped[float] = mapped_column(Float, nullable=False)
    percent_salary_hike: Mapped[float] = mapped_column(Float, nullable=False)
    performance_rating: Mapped[float] = mapped_column(Float, nullable=False)
    total_working_years: Mapped[float] = mapped_column(Float, nullable=False)
    training_times_last_year: Mapped[float] = mapped_column(Float, nullable=False)
    years_at_company: Mapped[float] = mapped_column(Float, nullable=False)
    years_in_current_role: Mapped[float] = mapped_column(Float, nullable=False)
    years_since_last_promotion: Mapped[float] = mapped_column(Float, nullable=False)
    years_with_curr_manager: Mapped[float] = mapped_column(Float, nullable=False)

    # Scale Values
    job_level: Mapped[float] = mapped_column(Float, nullable=False)
    job_involvement: Mapped[float] = mapped_column(Float, nullable=False)
    job_satisfaction: Mapped[float] = mapped_column(Float, nullable=False)
    environment_satisfaction: Mapped[float] = mapped_column(Float, nullable=False)
    relationship_satisfaction: Mapped[float] = mapped_column(Float, nullable=False)
    work_life_balance: Mapped[float] = mapped_column(Float, nullable=False)
    education: Mapped[float] = mapped_column(Float, nullable=False)
    standard_hours: Mapped[float] = mapped_column(Float, nullable=False)
    stock_option_level: Mapped[float] = mapped_column(Float, nullable=False)

    # Encodings
    business_travel_encoded: Mapped[float] = mapped_column(Float, nullable=False)
    gender_encoded: Mapped[float] = mapped_column(Float, nullable=False)
    over_time_encoded: Mapped[float] = mapped_column(Float, nullable=False)

    # One-hot: Marital Status
    marital_status_single: Mapped[float] = mapped_column(Float, nullable=False)
    marital_status_married: Mapped[float] = mapped_column(Float, nullable=False)
    marital_status_divorced: Mapped[float] = mapped_column(Float, nullable=False)

    # One-hot: Department
    department_sales: Mapped[float] = mapped_column(Float, nullable=False)
    department_research_development: Mapped[float] = mapped_column(Float, nullable=False)
    department_human_resources: Mapped[float] = mapped_column(Float, nullable=False)

    # One-hot: Education Field
    education_field_life_sciences: Mapped[float] = mapped_column(Float, nullable=False)
    education_field_medical: Mapped[float] = mapped_column(Float, nullable=False)
    education_field_marketing: Mapped[float] = mapped_column(Float, nullable=False)
    education_field_technical_degree: Mapped[float] = mapped_column(Float, nullable=False)
    education_field_human_resources: Mapped[float] = mapped_column(Float, nullable=False)
    education_field_other: Mapped[float] = mapped_column(Float, nullable=False)

    # One-hot: Job Role
    job_role_sales_executive: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_research_scientist: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_laboratory_technician: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_manufacturing_director: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_healthcare_representative: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_manager: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_sales_representative: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_research_director: Mapped[float] = mapped_column(Float, nullable=False)
    job_role_human_resources: Mapped[float] = mapped_column(Float, nullable=False)

    # Derived Features
    income_to_age_ratio: Mapped[float] = mapped_column(Float, nullable=False)
    tenure_to_age_ratio: Mapped[float] = mapped_column(Float, nullable=False)
    years_since_last_promotion_ratio: Mapped[float] = mapped_column(Float, nullable=False)
    income_per_working_year: Mapped[float] = mapped_column(Float, nullable=False)
    years_in_current_role_ratio: Mapped[float] = mapped_column(Float, nullable=False)
    years_with_curr_manager_ratio: Mapped[float] = mapped_column(Float, nullable=False)

    # Version Tracking
    feature_version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)


class AttritionPrediction(TimeStampedUUIDModel):
    """
    SQLAlchemy database model for storing ML prediction histories.
    """
    __tablename__ = "attrition_predictions"

    # Logical link to raw employees table (prep for microservice extraction)
    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True, nullable=False)
    
    risk_score: Mapped[float] = mapped_column(Float, nullable=False) # Attrition probability (0.0 to 1.0)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)  # LOW, MEDIUM, HIGH
    status: Mapped[str] = mapped_column(String(20), default="STABLE", nullable=False)  # STABLE, WATCHLIST, ACTION_REQUIRED
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    prediction_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationship to detailed SHAP explainer attributes
    explanation: Mapped["PredictionExplanation"] = relationship(
        "PredictionExplanation", 
        back_populates="prediction", 
        uselist=False,
        cascade="all, delete-orphan"
    )


class PredictionExplanation(Base):
    """
    SQLAlchemy database model for storing SHAP local explainability metrics.
    Uses standard Base declarative to keep ID referencing clean.
    """
    __tablename__ = "prediction_explanations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    prediction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("attrition_predictions.id", ondelete="CASCADE"), 
        unique=True, 
        nullable=False
    )
    
    # Store dynamic JSON mapping of SHAP local values
    # e.g., {"OverTime_Yes": 0.12, "MonthlyIncome": -0.05}
    feature_importances: Mapped[dict] = mapped_column(JSONB, nullable=False)
    
    # Store standard base value of the explainer
    baseline_value: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    prediction: Mapped["AttritionPrediction"] = relationship("AttritionPrediction", back_populates="explanation")
