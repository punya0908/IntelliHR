import uuid
from typing import Optional
from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.employee.domain.models import EmployeeDomainModel
from app.modules.employee.infrastructure.repositories_impl import SQLAlchemyEmployeeRepository
from app.modules.employee.use_cases.get_employee import GetEmployeeUseCase
from app.modules.employee.use_cases.create_employee import CreateEmployeeUseCase
from app.modules.employee.use_cases.update_employee import UpdateEmployeeUseCase
from app.modules.employee.use_cases.delete_employee import DeleteEmployeeUseCase
from app.modules.employee.use_cases.list_employees import ListEmployeesUseCase
from app.modules.employee.use_cases.import_employees import ImportEmployeesUseCase
from app.modules.employee.api.schemas import (
    EmployeeCreateSchema,
    EmployeeUpdateSchema,
    EmployeeResponseSchema,
    PaginatedEmployeeResponseSchema,
    ImportResponseSchema
)

router = APIRouter(prefix="/employees", tags=["Employees"])


def get_repository(db: Session = Depends(get_db)) -> SQLAlchemyEmployeeRepository:
    """
    Dependency provider returning the concrete SQLAlchemy employee repository implementation.
    """
    return SQLAlchemyEmployeeRepository(db)


@router.get("", response_model=PaginatedEmployeeResponseSchema, status_code=status.HTTP_200_OK)
def list_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: Optional[str] = Query(None, description="Search term across name, email, department, role"),
    department: Optional[str] = Query(None, description="Filter by department name"),
    job_role: Optional[str] = Query(None, description="Filter by job role name"),
    repo: SQLAlchemyEmployeeRepository = Depends(get_repository)
):
    """
    Query and paginate employees.
    Supports searching by string matches and filtering by exact departments and roles.
    """
    use_case = ListEmployeesUseCase(repo)
    records, total = use_case.execute(
        skip=skip,
        limit=limit,
        search=search,
        department=department,
        job_role=job_role
    )
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": records
    }


@router.get("/{id}", response_model=EmployeeResponseSchema, status_code=status.HTTP_200_OK)
def get_employee(
    id: uuid.UUID,
    repo: SQLAlchemyEmployeeRepository = Depends(get_repository)
):
    """
    Retrieve details for a single active employee.
    """
    use_case = GetEmployeeUseCase(repo)
    return use_case.execute(id)


@router.post("", response_model=EmployeeResponseSchema, status_code=status.HTTP_201_CREATED)
def create_employee(
    payload: EmployeeCreateSchema,
    repo: SQLAlchemyEmployeeRepository = Depends(get_repository)
):
    """
    Add a single new employee record.
    Checks uniqueness of Employee Number and email before insert.
    """
    use_case = CreateEmployeeUseCase(repo)
    domain_entity = EmployeeDomainModel(**payload.model_dump())
    return use_case.execute(domain_entity)


@router.put("/{id}", response_model=EmployeeResponseSchema, status_code=status.HTTP_200_OK)
def update_employee(
    id: uuid.UUID,
    payload: EmployeeUpdateSchema,
    repo: SQLAlchemyEmployeeRepository = Depends(get_repository)
):
    """
    Edit details for an active employee.
    """
    use_case = UpdateEmployeeUseCase(repo)
    domain_entity = EmployeeDomainModel(**payload.model_dump())
    return use_case.execute(id, domain_entity)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(
    id: uuid.UUID,
    repo: SQLAlchemyEmployeeRepository = Depends(get_repository)
):
    """
    Soft deletes an employee record by setting is_active = False.
    """
    use_case = DeleteEmployeeUseCase(repo)
    use_case.execute(id)
    return None


@router.post("/import", response_model=ImportResponseSchema, status_code=status.HTTP_200_OK)
async def import_employees(
    file: UploadFile = File(..., description="Multipart CSV file containing IBM HR Analytics columns"),
    repo: SQLAlchemyEmployeeRepository = Depends(get_repository)
):
    """
    Batch import employee records from a CSV file.
    Validates types and constraints, generating mock identities if names/emails are absent.
    """
    content = await file.read()
    csv_text = content.decode("utf-8")
    
    use_case = ImportEmployeesUseCase(repo)
    success_count, errors = use_case.execute(csv_text)
    
    return {
        "success_count": success_count,
        "errors": errors
    }
