from typing import Dict, Any, List


class PreprocessingPipeline:
    """
    Pure reusable preprocessors for data validation, missing value imputation, 
    categorical encoding, and derived feature generation.
    Decoupled from frameworks and database drivers.
    """

    @staticmethod
    def impute_numeric(val: Any, default: float) -> float:
        """
        Imputes missing values with a default baseline value.
        """
        try:
            if val is None:
                return default
            return float(val)
        except (ValueError, TypeError):
            return default

    @staticmethod
    def encode_business_travel(travel: str) -> float:
        """
        Ordinal encoding: Non-Travel -> 0.0, Travel_Rarely -> 1.0, Travel_Frequently -> 2.0.
        """
        mapping = {
            "non-travel": 0.0,
            "travel_rarely": 1.0,
            "travel_frequently": 2.0
        }
        return mapping.get(str(travel).strip().lower(), 0.0)

    @staticmethod
    def encode_gender(gender: str) -> float:
        """
        Binary encoding: Female -> 0.0, Male -> 1.0, Non-binary/Other -> 0.5.
        """
        g_clean = str(gender).strip().lower()
        if g_clean == "male":
            return 1.0
        elif g_clean == "female":
            return 0.0
        return 0.5

    @staticmethod
    def encode_over_time(over_time: str) -> float:
        """
        Binary encoding: Yes -> 1.0, No -> 0.0.
        """
        return 1.0 if str(over_time).strip().lower() == "yes" else 0.0

    @staticmethod
    def one_hot_encode(value: str, categories: List[str], prefix: str) -> Dict[str, float]:
        """
        Helper to perform one-hot encoding for a list of string categories.
        Returns a dictionary representing key-value assignments.
        """
        val_clean = str(value).strip().lower().replace(" ", "_").replace("&", "and").replace("-", "_")
        result = {}
        for cat in categories:
            cat_clean = cat.lower().replace(" ", "_").replace("&", "and").replace("-", "_")
            result[f"{prefix}_{cat_clean}"] = 1.0 if val_clean == cat_clean else 0.0
        return result

    @classmethod
    def process_record(cls, employee: Any) -> Dict[str, Any]:
        """
        Transforms raw employee parameters into a dictionary matching Feature Store keys.
        Supports both SQLAlchemy DB models and Dict/Object structures.
        """
        # Read attributes dynamically (supports dict and object models)
        def get_attr(obj: Any, name: str, default: Any = None) -> Any:
            if isinstance(obj, dict):
                return obj.get(name, default)
            return getattr(obj, name, default)

        # Impute numeric baselines
        age = cls.impute_numeric(get_attr(employee, "age"), 30.0)
        distance_from_home = cls.impute_numeric(get_attr(employee, "distance_from_home"), 1.0)
        monthly_income = cls.impute_numeric(get_attr(employee, "monthly_income"), 5000.0)
        num_companies_worked = cls.impute_numeric(get_attr(employee, "num_companies_worked"), 1.0)
        percent_salary_hike = cls.impute_numeric(get_attr(employee, "percent_salary_hike"), 10.0)
        performance_rating = cls.impute_numeric(get_attr(employee, "performance_rating"), 3.0)
        total_working_years = cls.impute_numeric(get_attr(employee, "total_working_years"), 5.0)
        training_times_last_year = cls.impute_numeric(get_attr(employee, "training_times_last_year"), 2.0)
        years_at_company = cls.impute_numeric(get_attr(employee, "years_at_company"), 3.0)
        years_in_current_role = cls.impute_numeric(get_attr(employee, "years_in_current_role"), 2.0)
        years_since_last_promotion = cls.impute_numeric(get_attr(employee, "years_since_last_promotion"), 1.0)
        years_with_curr_manager = cls.impute_numeric(get_attr(employee, "years_with_curr_manager"), 2.0)

        job_level = cls.impute_numeric(get_attr(employee, "job_level"), 1.0)
        job_involvement = cls.impute_numeric(get_attr(employee, "job_involvement"), 3.0)
        job_satisfaction = cls.impute_numeric(get_attr(employee, "job_satisfaction"), 3.0)
        environment_satisfaction = cls.impute_numeric(get_attr(employee, "environment_satisfaction"), 3.0)
        relationship_satisfaction = cls.impute_numeric(get_attr(employee, "relationship_satisfaction"), 3.0)
        work_life_balance = cls.impute_numeric(get_attr(employee, "work_life_balance"), 3.0)
        education = cls.impute_numeric(get_attr(employee, "education"), 3.0)
        standard_hours = cls.impute_numeric(get_attr(employee, "standard_hours"), 80.0)
        stock_option_level = cls.impute_numeric(get_attr(employee, "stock_option_level"), 0.0)

        # Category encodings
        business_travel_encoded = cls.encode_business_travel(get_attr(employee, "business_travel", ""))
        gender_encoded = cls.encode_gender(get_attr(employee, "gender", ""))
        over_time_encoded = cls.encode_over_time(get_attr(employee, "over_time", ""))

        # One-hot encodes
        marital_cats = ["single", "married", "divorced"]
        marital_enc = cls.one_hot_encode(get_attr(employee, "marital_status", ""), marital_cats, "marital_status")

        dept_cats = ["sales", "research_development", "human_resources"]
        dept_enc = cls.one_hot_encode(get_attr(employee, "department", ""), dept_cats, "department")

        edu_cats = ["life_sciences", "medical", "marketing", "technical_degree", "human_resources", "other"]
        edu_enc = cls.one_hot_encode(get_attr(employee, "education_field", ""), edu_cats, "education_field")

        role_cats = [
            "sales_executive", "research_scientist", "laboratory_technician",
            "manufacturing_director", "healthcare_representative", "manager",
            "sales_representative", "research_director", "human_resources"
        ]
        role_enc = cls.one_hot_encode(get_attr(employee, "job_role", ""), role_cats, "job_role")

        # Compute Derived features (safeguarding division by zero using max(var, 1.0) or custom bounds)
        income_to_age_ratio = monthly_income / max(age, 1.0)
        tenure_to_age_ratio = years_at_company / max(age, 1.0)
        years_since_last_promotion_ratio = years_since_last_promotion / max(years_at_company, 1.0)
        income_per_working_year = monthly_income / max(total_working_years, 1.0)
        years_in_current_role_ratio = years_in_current_role / max(years_at_company, 1.0)
        years_with_curr_manager_ratio = years_with_curr_manager / max(years_at_company, 1.0)

        # Assemble full dict
        features = {
            "employee_id": get_attr(employee, "id"),
            "age": age,
            "distance_from_home": distance_from_home,
            "monthly_income": monthly_income,
            "num_companies_worked": num_companies_worked,
            "percent_salary_hike": percent_salary_hike,
            "performance_rating": performance_rating,
            "total_working_years": total_working_years,
            "training_times_last_year": training_times_last_year,
            "years_at_company": years_at_company,
            "years_in_current_role": years_in_current_role,
            "years_since_last_promotion": years_since_last_promotion,
            "years_with_curr_manager": years_with_curr_manager,
            "job_level": job_level,
            "job_involvement": job_involvement,
            "job_satisfaction": job_satisfaction,
            "environment_satisfaction": environment_satisfaction,
            "relationship_satisfaction": relationship_satisfaction,
            "work_life_balance": work_life_balance,
            "education": education,
            "standard_hours": standard_hours,
            "stock_option_level": stock_option_level,
            "business_travel_encoded": business_travel_encoded,
            "gender_encoded": gender_encoded,
            "over_time_encoded": over_time_encoded,
            **marital_enc,
            **dept_enc,
            **edu_enc,
            **role_enc,
            "income_to_age_ratio": income_to_age_ratio,
            "tenure_to_age_ratio": tenure_to_age_ratio,
            "years_since_last_promotion_ratio": years_since_last_promotion_ratio,
            "income_per_working_year": income_per_working_year,
            "years_in_current_role_ratio": years_in_current_role_ratio,
            "years_with_curr_manager_ratio": years_with_curr_manager_ratio,
            "feature_version": "1.0.0"
        }

        return features
