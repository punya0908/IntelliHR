from app.core.exceptions import DomainException
from fastapi import status


class EmployeeNotFoundException(DomainException):
    """
    Raised when a requested employee record does not exist or is inactive.
    """
    def __init__(self, employee_id: str):
        super().__init__(
            message=f"Employee with ID {employee_id} was not found.",
            code="EMPLOYEE_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND
        )


class EmployeeNumberNotFoundException(DomainException):
    """
    Raised when an employee record is requested by employee_number but doesn't exist.
    """
    def __init__(self, employee_number: int):
        super().__init__(
            message=f"Employee with employee number {employee_number} was not found.",
            code="EMPLOYEE_NUMBER_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND
        )


class DuplicateEmployeeException(DomainException):
    """
    Raised when trying to create an employee with an existing employee_number or email.
    """
    def __init__(self, message: str):
        super().__init__(
            message=message,
            code="DUPLICATE_EMPLOYEE",
            status_code=status.HTTP_400_BAD_REQUEST
        )
