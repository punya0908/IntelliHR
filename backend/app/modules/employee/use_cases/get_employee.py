import uuid
from typing import Optional
from app.modules.employee.domain.models import EmployeeDomainModel
from app.modules.employee.domain.exceptions import EmployeeNotFoundException
from app.modules.employee.interfaces.repositories import IEmployeeRepository


class GetEmployeeUseCase:
    """
    Business use case to retrieve a single active employee record.
    """
    def __init__(self, repository: IEmployeeRepository):
        self.repository = repository

    def execute(self, employee_id: uuid.UUID) -> EmployeeDomainModel:
        employee = self.repository.get_by_id(employee_id)
        if not employee:
            raise EmployeeNotFoundException(str(employee_id))
        return employee
