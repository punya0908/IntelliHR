import uuid
from typing import Any, Optional
from app.modules.employee.interfaces.repositories import IEmployeeRepository
from app.modules.analytics.domain.features import EmployeeFeaturesDomainModel
from app.modules.analytics.domain.preprocessors import PreprocessingPipeline
from app.modules.analytics.interfaces.repositories import IFeatureStoreRepository


class GenerateFeaturesUseCase:
    """
    Business use case to parse an employee record, run the preprocessing
    pipeline to extract and encode ML-ready features, and save/upsert them
    into the Feature Store repository.
    """
    def __init__(
        self,
        employee_repo: IEmployeeRepository,
        feature_repo: IFeatureStoreRepository
    ):
        self.employee_repo = employee_repo
        self.feature_repo = feature_repo

    def execute(self, employee_id: uuid.UUID) -> EmployeeFeaturesDomainModel:
        """
        Retrieves the employee by ID, executes extraction, and saves features.
        """
        employee = self.employee_repo.get_by_id(employee_id)
        if not employee:
            raise ValueError(f"Employee with ID {employee_id} does not exist.")

        return self.execute_with_record(employee)

    def execute_with_record(self, employee_record: Any) -> EmployeeFeaturesDomainModel:
        """
        Executes feature extraction directly from a database entity or dictionary,
        saving the generated parameters in the feature store.
        """
        # Run preprocessor mappings
        feature_data = PreprocessingPipeline.process_record(employee_record)
        
        # Instantiate domain model to validate Pydantic constraints
        feature_domain = EmployeeFeaturesDomainModel(**feature_data)
        
        # Save / Upsert to DB
        return self.feature_repo.save(feature_domain)
