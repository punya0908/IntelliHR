import uuid
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from app.modules.employee.domain.models import EmployeeDomainModel


class IEmployeeRepository(ABC):
    """
    Interface definition for Employee database transactions.
    Decoupled from specific database drivers, following the Repository Pattern.
    """

    @abstractmethod
    def get_by_id(self, employee_id: uuid.UUID) -> Optional[EmployeeDomainModel]:
        """
        Retrieves a single active employee by their UUID.
        """
        pass

    @abstractmethod
    def get_by_employee_number(self, employee_number: int) -> Optional[EmployeeDomainModel]:
        """
        Retrieves an employee by their unique enterprise number.
        """
        pass

    @abstractmethod
    def list(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        department: Optional[str] = None,
        job_role: Optional[str] = None,
        include_inactive: bool = False
    ) -> Tuple[List[EmployeeDomainModel], int]:
        """
        Retrieves a paginated list of employees with search and filter parameters applied.
        Returns a tuple of (employees_list, total_count).
        """
        pass

    @abstractmethod
    def add(self, employee: EmployeeDomainModel) -> EmployeeDomainModel:
        """
        Adds a new employee record to the database.
        """
        pass

    @abstractmethod
    def update(self, employee_id: uuid.UUID, employee: EmployeeDomainModel) -> Optional[EmployeeDomainModel]:
        """
        Updates an existing employee record.
        """
        pass

    @abstractmethod
    def soft_delete(self, employee_id: uuid.UUID) -> bool:
        """
        Executes a soft delete on an employee record by setting is_active = False.
        """
        pass

    @abstractmethod
    def bulk_add(self, employees: List[EmployeeDomainModel]) -> int:
        """
        Inserts a list of employee records in bulk. Returns the count of successfully imported records.
        """
        pass
