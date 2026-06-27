import uuid
from abc import ABC, abstractmethod
from typing import List, Optional
from app.modules.analytics.domain.features import EmployeeFeaturesDomainModel


class IFeatureStoreRepository(ABC):
    """
    Interface definition for Feature Store data transactions.
    Decoupled from specific database drivers.
    """

    @abstractmethod
    def get_by_employee_id(self, employee_id: uuid.UUID) -> Optional[EmployeeFeaturesDomainModel]:
        """
        Retrieves feature records for a specific employee UUID.
        """
        pass

    @abstractmethod
    def save(self, features: EmployeeFeaturesDomainModel) -> EmployeeFeaturesDomainModel:
        """
        Inserts or updates (upserts) processed feature records for an employee.
        """
        pass

    @abstractmethod
    def bulk_save(self, features_list: List[EmployeeFeaturesDomainModel]) -> int:
        """
        Inserts a list of employee feature records in bulk.
        Returns the count of successfully saved features.
        """
        pass
