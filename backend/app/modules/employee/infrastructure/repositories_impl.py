import uuid
from typing import List, Optional, Tuple
from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session
from app.modules.employee.domain.models import EmployeeDomainModel
from app.modules.employee.infrastructure.db_models import Employee
from app.modules.employee.interfaces.repositories import IEmployeeRepository


class SQLAlchemyEmployeeRepository(IEmployeeRepository):
    """
    SQLAlchemy implementation of the Employee repository interface.
    Translates repository calls to PostgreSQL query executions using SQLAlchemy 2.0 select.
    """

    def __init__(self, session: Session):
        self.session = session

    def _to_domain(self, db_employee: Employee) -> EmployeeDomainModel:
        """
        Maps a SQLAlchemy DB model instance to a clean Domain model instance.
        """
        return EmployeeDomainModel.model_validate(db_employee)

    def _to_db_dict(self, domain_employee: EmployeeDomainModel) -> dict:
        """
        Dumps domain model fields to a dict, removing fields handled by DB (id, timestamp).
        """
        data = domain_employee.model_dump()
        if "id" in data and data["id"] is None:
            data.pop("id")
        if "created_at" in data:
            data.pop("created_at")
        if "updated_at" in data:
            data.pop("updated_at")
        return data

    def get_by_id(self, employee_id: uuid.UUID) -> Optional[EmployeeDomainModel]:
        stmt = select(Employee).where(Employee.id == employee_id, Employee.is_active == True)
        result = self.session.execute(stmt).scalar_one_or_none()
        return self._to_domain(result) if result else None

    def get_by_employee_number(self, employee_number: int) -> Optional[EmployeeDomainModel]:
        stmt = select(Employee).where(Employee.employee_number == employee_number, Employee.is_active == True)
        result = self.session.execute(stmt).scalar_one_or_none()
        return self._to_domain(result) if result else None

    def list(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        department: Optional[str] = None,
        job_role: Optional[str] = None,
        include_inactive: bool = False
    ) -> Tuple[List[EmployeeDomainModel], int]:
        # Formulate query
        query = select(Employee)
        
        # Soft delete filter
        if not include_inactive:
            query = query.where(Employee.is_active == True)
            
        # Category filtering
        if department:
            query = query.where(Employee.department.ilike(department))
        if job_role:
            query = query.where(Employee.job_role.ilike(job_role))
            
        # Text searching
        if search:
            search_pattern = f"%{search}%"
            query = query.where(
                or_(
                    Employee.first_name.ilike(search_pattern),
                    Employee.last_name.ilike(search_pattern),
                    Employee.email.ilike(search_pattern),
                    Employee.department.ilike(search_pattern),
                    Employee.job_role.ilike(search_pattern)
                )
            )

        # Get total count before pagination limits
        count_stmt = select(func.count()).select_from(query.subquery())
        total_count = self.session.execute(count_stmt).scalar() or 0

        # Apply pagination and sorting
        query = query.order_by(Employee.last_name.asc(), Employee.first_name.asc())
        query = query.offset(skip).limit(limit)
        
        db_records = self.session.execute(query).scalars().all()
        domain_records = [self._to_domain(record) for record in db_records]
        
        return domain_records, total_count

    def add(self, employee: EmployeeDomainModel) -> EmployeeDomainModel:
        db_data = self._to_db_dict(employee)
        db_employee = Employee(**db_data)
        self.session.add(db_employee)
        self.session.commit()
        self.session.refresh(db_employee)
        return self._to_domain(db_employee)

    def update(self, employee_id: uuid.UUID, employee: EmployeeDomainModel) -> Optional[EmployeeDomainModel]:
        stmt = select(Employee).where(Employee.id == employee_id, Employee.is_active == True)
        db_employee = self.session.execute(stmt).scalar_one_or_none()
        
        if not db_employee:
            return None
            
        # Update columns from domain data
        update_data = self._to_db_dict(employee)
        for key, value in update_data.items():
            setattr(db_employee, key, value)
            
        self.session.commit()
        self.session.refresh(db_employee)
        return self._to_domain(db_employee)

    def soft_delete(self, employee_id: uuid.UUID) -> bool:
        stmt = select(Employee).where(Employee.id == employee_id, Employee.is_active == True)
        db_employee = self.session.execute(stmt).scalar_one_or_none()
        
        if not db_employee:
            return False
            
        db_employee.is_active = False
        self.session.commit()
        return True

    def bulk_add(self, employees: List[EmployeeDomainModel]) -> int:
        db_objects = []
        for emp in employees:
            db_data = self._to_db_dict(emp)
            # Assign id explicitly if defined, otherwise generate UUID in python to speed up transaction
            if emp.id:
                db_data["id"] = emp.id
            db_objects.append(Employee(**db_data))
            
        for obj in db_objects:
            self.session.add(obj)
        self.session.commit()
        return len(db_objects)

