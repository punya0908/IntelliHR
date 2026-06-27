import uuid
from app.modules.employee.domain.exceptions import EmployeeNotFoundException
from app.modules.employee.interfaces.repositories import IEmployeeRepository


class DeleteEmployeeUseCase:
    """
    Business use case executing a soft delete on an employee record.
    Sets is_active to False so the employee is omitted from standard operations.
    """
    def __init__(self, repository: IEmployeeRepository):
        self.repository = repository

    def execute(self, employee_id: uuid.UUID) -> None:
        success = self.repository.soft_delete(employee_id)
        if not success:
            raise EmployeeNotFoundException(str(employee_id))
