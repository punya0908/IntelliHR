from app.modules.employee.domain.models import EmployeeDomainModel
from app.modules.employee.domain.exceptions import DuplicateEmployeeException
from app.modules.employee.interfaces.repositories import IEmployeeRepository


class CreateEmployeeUseCase:
    """
    Business use case to validate and register a new employee.
    Enforces uniqueness of the enterprise Employee Number.
    """
    def __init__(self, repository: IEmployeeRepository):
        self.repository = repository

    def execute(self, employee_data: EmployeeDomainModel) -> EmployeeDomainModel:
        # Check unique constraint on employee number
        existing = self.repository.get_by_employee_number(employee_data.employee_number)
        if existing:
            raise DuplicateEmployeeException(
                f"An employee with employee number {employee_data.employee_number} already exists."
            )

        # Check unique constraint on email by listing
        # Since IEmployeeRepository has no direct get_by_email, we can search email via list
        # or handle standard DB unique exception in the infrastructure layer.
        # But to be robust and provide clear domain messaging, let's check it:
        match_list, total = self.repository.list(limit=1, search=employee_data.email)
        for emp in match_list:
            if emp.email.lower() == employee_data.email.lower():
                raise DuplicateEmployeeException(
                    f"An employee with email {employee_data.email} already exists."
                )

        return self.repository.add(employee_data)
