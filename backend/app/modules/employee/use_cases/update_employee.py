import uuid
from app.modules.employee.domain.models import EmployeeDomainModel
from app.modules.employee.domain.exceptions import EmployeeNotFoundException, DuplicateEmployeeException
from app.modules.employee.interfaces.repositories import IEmployeeRepository


class UpdateEmployeeUseCase:
    """
    Business use case to update an existing employee record.
    """
    def __init__(self, repository: IEmployeeRepository):
        self.repository = repository

    def execute(self, employee_id: uuid.UUID, employee_data: EmployeeDomainModel) -> EmployeeDomainModel:
        # Check existence
        existing = self.repository.get_by_id(employee_id)
        if not existing:
            raise EmployeeNotFoundException(str(employee_id))

        # Check unique constraint on employee number if changed
        if employee_data.employee_number != existing.employee_number:
            conflict = self.repository.get_by_employee_number(employee_data.employee_number)
            if conflict and conflict.id != employee_id:
                raise DuplicateEmployeeException(
                    f"An employee with employee number {employee_data.employee_number} already exists."
                )

        # Check unique constraint on email if changed
        if employee_data.email.lower() != existing.email.lower():
            match_list, _ = self.repository.list(limit=5, search=employee_data.email)
            for emp in match_list:
                if emp.email.lower() == employee_data.email.lower() and emp.id != employee_id:
                    raise DuplicateEmployeeException(
                        f"An employee with email {employee_data.email} already exists."
                    )

        updated_emp = self.repository.update(employee_id, employee_data)
        if not updated_emp:
            raise EmployeeNotFoundException(str(employee_id))
        return updated_emp
