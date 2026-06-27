from typing import List, Optional, Tuple
from app.modules.employee.domain.models import EmployeeDomainModel
from app.modules.employee.interfaces.repositories import IEmployeeRepository


class ListEmployeesUseCase:
    """
    Business use case to query, search, and paginate employees.
    """
    def __init__(self, repository: IEmployeeRepository):
        self.repository = repository

    def execute(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        department: Optional[str] = None,
        job_role: Optional[str] = None,
        include_inactive: bool = False
    ) -> Tuple[List[EmployeeDomainModel], int]:
        return self.repository.list(
            skip=skip,
            limit=limit,
            search=search,
            department=department,
            job_role=job_role,
            include_inactive=include_inactive
        )
