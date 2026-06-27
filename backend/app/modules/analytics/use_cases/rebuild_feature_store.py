from typing import List
from app.modules.employee.interfaces.repositories import IEmployeeRepository
from app.modules.analytics.domain.features import EmployeeFeaturesDomainModel
from app.modules.analytics.domain.preprocessors import PreprocessingPipeline
from app.modules.analytics.interfaces.repositories import IFeatureStoreRepository


class RebuildFeatureStoreUseCase:
    """
    Business use case to batch-reprocess all active employee records,
    re-generating and updating their corresponding features in the Feature Store.
    """
    def __init__(
        self,
        employee_repo: IEmployeeRepository,
        feature_repo: IFeatureStoreRepository
    ):
        self.employee_repo = employee_repo
        self.feature_repo = feature_repo

    def execute(self, batch_size: int = 100) -> int:
        """
        Loops through all active employees in pages and batch saves their processed features.
        Returns the count of successfully processed feature store rows.
        """
        processed_count = 0
        skip = 0

        while True:
            # Query active employees page by page
            employees, total = self.employee_repo.list(
                skip=skip,
                limit=batch_size,
                include_inactive=False
            )
            
            if not employees:
                break

            features_batch: List[EmployeeFeaturesDomainModel] = []
            for emp in employees:
                # Preprocess parameters
                feature_data = PreprocessingPipeline.process_record(emp)
                feature_domain = EmployeeFeaturesDomainModel(**feature_data)
                features_batch.append(feature_domain)

            # Bulk save in database
            if features_batch:
                processed_count += self.feature_repo.bulk_save(features_batch)

            skip += batch_size
            if skip >= total or len(employees) < batch_size:
                break

        return processed_count
