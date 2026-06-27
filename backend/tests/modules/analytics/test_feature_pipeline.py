import uuid
from app.modules.analytics.domain.features import EmployeeFeaturesDomainModel
from app.modules.analytics.domain.preprocessors import PreprocessingPipeline


def test_impute_missing_values():
    """
    Verify missing numeric parameters are imputed with appropriate baselines.
    """
    assert PreprocessingPipeline.impute_numeric(None, 42.0) == 42.0
    assert PreprocessingPipeline.impute_numeric("invalid", 42.0) == 42.0
    assert PreprocessingPipeline.impute_numeric(12.5, 42.0) == 12.5


def test_business_travel_encoding():
    """
    Verify Travel categories map correctly to ordinal values.
    """
    assert PreprocessingPipeline.encode_business_travel("non-travel") == 0.0
    assert PreprocessingPipeline.encode_business_travel("Travel_Rarely") == 1.0
    assert PreprocessingPipeline.encode_business_travel("Travel_Frequently") == 2.0
    assert PreprocessingPipeline.encode_business_travel("unknown") == 0.0


def test_gender_encoding():
    """
    Verify Gender maps to binary configurations.
    """
    assert PreprocessingPipeline.encode_gender("Male") == 1.0
    assert PreprocessingPipeline.encode_gender("Female") == 0.0
    assert PreprocessingPipeline.encode_gender("Non-binary") == 0.5


def test_overtime_encoding():
    """
    Verify OverTime string mappings.
    """
    assert PreprocessingPipeline.encode_over_time("Yes") == 1.0
    assert PreprocessingPipeline.encode_over_time("No") == 0.0


def test_one_hot_encoding():
    """
    Verify One-hot mappings create correct keys and values.
    """
    categories = ["single", "married", "divorced"]
    res_single = PreprocessingPipeline.one_hot_encode("Single", categories, "marital")
    assert res_single["marital_single"] == 1.0
    assert res_single["marital_married"] == 0.0
    assert res_single["marital_divorced"] == 0.0

    res_divorced = PreprocessingPipeline.one_hot_encode("Divorced", categories, "marital")
    assert res_divorced["marital_single"] == 0.0
    assert res_divorced["marital_married"] == 0.0
    assert res_divorced["marital_divorced"] == 1.0


def test_process_record_end_to_end():
    """
    Verify the preprocessor processes an Employee dict/object correctly,
    outputs derived features, and matches Pydantic expectations.
    """
    mock_employee = {
        "id": uuid.uuid4(),
        "age": 40,
        "gender": "Female",
        "marital_status": "Married",
        "department": "Research & Development",
        "job_role": "Research Scientist",
        "job_level": 2,
        "business_travel": "Travel_Frequently",
        "distance_from_home": 8,
        "over_time": "Yes",
        "standard_hours": 80,
        "monthly_income": 6000.0,
        "monthly_rate": 12000,
        "hourly_rate": 60,
        "daily_rate": 600,
        "percent_salary_hike": 15,
        "num_companies_worked": 2,
        "stock_option_level": 1,
        "job_involvement": 3,
        "job_satisfaction": 4,
        "environment_satisfaction": 3,
        "relationship_satisfaction": 3,
        "work_life_balance": 3,
        "performance_rating": 3,
        "education": 3,
        "education_field": "Life Sciences",
        "total_working_years": 10,
        "training_times_last_year": 3,
        "years_at_company": 5,
        "years_in_current_role": 4,
        "years_since_last_promotion": 1,
        "years_with_curr_manager": 4
    }

    features_dict = PreprocessingPipeline.process_record(mock_employee)

    # Instantiate model to verify type compatibility
    domain_features = EmployeeFeaturesDomainModel(**features_dict)

    # Check key features
    assert domain_features.employee_id == mock_employee["id"]
    assert domain_features.age == 40.0
    assert domain_features.gender_encoded == 0.0
    assert domain_features.over_time_encoded == 1.0
    assert domain_features.business_travel_encoded == 2.0
    
    # Check one-hot values
    assert domain_features.marital_status_married == 1.0
    assert domain_features.marital_status_single == 0.0
    assert domain_features.department_research_development == 1.0
    assert domain_features.department_sales == 0.0
    assert domain_features.job_role_research_scientist == 1.0
    assert domain_features.job_role_manager == 0.0

    # Check derived metrics (MonthlyIncome / Age = 6000 / 40 = 150)
    assert domain_features.income_to_age_ratio == 150.0
    # tenure to age ratio: 5 / 40 = 0.125
    assert domain_features.tenure_to_age_ratio == 0.125
    # years since last promotion ratio: 1 / 5 = 0.2
    assert domain_features.years_since_last_promotion_ratio == 0.2
