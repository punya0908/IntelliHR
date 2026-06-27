import csv
import io
import uuid
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Employee
from app.schemas import EmployeeCreateSchema, EmployeeUpdateSchema, EmployeeResponseSchema, PaginatedEmployeeResponseSchema, ImportResponseSchema
from app.security import RoleChecker

router = APIRouter(prefix="/employees", tags=["Employee Directory"])
admin_or_hr = RoleChecker(["ADMIN", "HR_MANAGER"])

@router.get("", response_model=PaginatedEmployeeResponseSchema)
def list_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=500),
    search: Optional[str] = Query(None, description="Search term across name, email, department, role"),
    department: Optional[str] = Query(None, description="Filter by department"),
    job_role: Optional[str] = Query(None, description="Filter by job role"),
    db: Session = Depends(get_db),
    claims: dict = Depends(admin_or_hr)
):
    """Retrieves paginated active employees with search and department/role filtering."""
    query = db.query(Employee).filter(Employee.is_active == True)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Employee.first_name.ilike(search_term),
                Employee.last_name.ilike(search_term),
                Employee.email.ilike(search_term),
                Employee.department.ilike(search_term),
                Employee.job_role.ilike(search_term)
            )
        )
    
    if department:
        query = query.filter(Employee.department.ilike(department))
    if job_role:
        query = query.filter(Employee.job_role.ilike(job_role))
        
    total = query.count()
    data = query.offset(skip).limit(limit).all()
    return {"total": total, "skip": skip, "limit": limit, "data": data}

@router.get("/{id}", response_model=EmployeeResponseSchema)
def get_employee(id: uuid.UUID, db: Session = Depends(get_db), claims: dict = Depends(admin_or_hr)):
    """Retrieves a single active employee profile."""
    emp = db.query(Employee).filter(Employee.id == id, Employee.is_active == True).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    return emp

@router.post("", response_model=EmployeeResponseSchema, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreateSchema, db: Session = Depends(get_db), claims: dict = Depends(admin_or_hr)):
    """Creates a new employee record after validating uniqueness of email and employee number."""
    # Check duplicates
    if db.query(Employee).filter(Employee.employee_number == payload.employee_number).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Employee number {payload.employee_number} already exists"
        )
    if db.query(Employee).filter(Employee.email == payload.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email {payload.email} already exists"
        )

    new_emp = Employee(**payload.model_dump())
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    return new_emp

@router.put("/{id}", response_model=EmployeeResponseSchema)
def update_employee(id: uuid.UUID, payload: EmployeeUpdateSchema, db: Session = Depends(get_db), claims: dict = Depends(admin_or_hr)):
    """Updates an existing employee profile."""
    emp = db.query(Employee).filter(Employee.id == id, Employee.is_active == True).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
        
    # Check duplicates for updated unique values
    existing_num = db.query(Employee).filter(Employee.employee_number == payload.employee_number, Employee.id != id).first()
    if existing_num:
        raise HTTPException(status_code=400, detail="Employee number already in use by another record")
        
    existing_email = db.query(Employee).filter(Employee.email == payload.email, Employee.id != id).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already in use by another record")

    for key, value in payload.model_dump().items():
        setattr(emp, key, value)
        
    db.commit()
    db.refresh(emp)
    return emp

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(id: uuid.UUID, db: Session = Depends(get_db), claims: dict = Depends(admin_or_hr)):
    """Soft deletes an employee by setting is_active = False."""
    emp = db.query(Employee).filter(Employee.id == id, Employee.is_active == True).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    
    emp.is_active = False
    db.commit()
    return None

@router.post("/import", response_model=ImportResponseSchema)
async def import_employees(
    file: UploadFile = File(..., description="Multipart CSV containing IBM HR Columns"),
    db: Session = Depends(get_db),
    claims: dict = Depends(admin_or_hr)
):
    """
    Parses a CSV file containing IBM HR Analytics headers and bulk imports employee records.
    Generates mock names/emails if not present in the CSV.
    """
    content = await file.read()
    csv_text = content.decode("utf-8").strip()
    
    # Set up CSV reader
    csv_file = io.StringIO(csv_text)
    reader = csv.DictReader(csv_file)
    
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty or lacks headers")
        
    normalized_headers = {h.lower().replace("_", ""): h for h in reader.fieldnames}
    
    def get_val(row: dict, key: str, default: Any = None) -> Any:
        norm_key = key.lower().replace("_", "")
        actual_header = normalized_headers.get(norm_key)
        if actual_header and row.get(actual_header) is not None:
            return row[actual_header].strip()
        return default

    success_count = 0
    errors = []
    employees_to_import = []
    seen_employee_numbers = set()

    for idx, row in enumerate(reader, start=2):
        try:
            # Parse unique employee number
            emp_num_str = get_val(row, "EmployeeNumber") or get_val(row, "EmployeeId")
            if not emp_num_str:
                errors.append({"row": idx, "error": "Missing unique identifier 'EmployeeNumber' or 'EmployeeId'"})
                continue
                
            emp_number = int(emp_num_str)
            if emp_number in seen_employee_numbers:
                errors.append({"row": idx, "error": f"Duplicate EmployeeNumber {emp_number} in CSV"})
                continue
                
            # Check database for existing employee number
            existing_db = db.query(Employee).filter(Employee.employee_number == emp_number).first()
            if existing_db:
                errors.append({"row": idx, "error": f"EmployeeNumber {emp_number} already exists in database"})
                continue

            # Identity details
            first_name = get_val(row, "FirstName") or "Employee"
            last_name = get_val(row, "LastName") or f"#{emp_number}"
            email = get_val(row, "Email") or f"emp_{emp_number}@intellihr.com"

            # Check database for existing email
            existing_email = db.query(Employee).filter(Employee.email == email).first()
            if existing_email:
                errors.append({"row": idx, "error": f"Email {email} already exists in database"})
                continue

            # Map the CSV columns
            domain_data = {
                "employee_number": emp_number,
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
                "age": int(get_val(row, "Age", 30)),
                "gender": get_val(row, "Gender", "Male"),
                "marital_status": get_val(row, "MaritalStatus", "Single"),
                "department": get_val(row, "Department", "Research & Development"),
                "job_role": get_val(row, "JobRole", "Research Scientist"),
                "job_level": int(get_val(row, "JobLevel", 1)),
                "business_travel": get_val(row, "BusinessTravel", "Travel_Rarely"),
                "distance_from_home": int(get_val(row, "DistanceFromHome", 1)),
                "over_time": get_val(row, "OverTime", "No"),
                "standard_hours": int(get_val(row, "StandardHours", 80)),
                "monthly_income": float(get_val(row, "MonthlyIncome", 5000.0)),
                "monthly_rate": int(get_val(row, "MonthlyRate", 10000)),
                "hourly_rate": int(get_val(row, "HourlyRate", 50)),
                "daily_rate": int(get_val(row, "DailyRate", 500)),
                "percent_salary_hike": int(get_val(row, "PercentSalaryHike", 10)),
                "num_companies_worked": int(get_val(row, "NumCompaniesWorked", 1)),
                "stock_option_level": int(get_val(row, "StockOptionLevel", 0)),
                "job_involvement": int(get_val(row, "JobInvolvement", 3)),
                "job_satisfaction": int(get_val(row, "JobSatisfaction", 3)),
                "environment_satisfaction": int(get_val(row, "EnvironmentSatisfaction", 3)),
                "relationship_satisfaction": int(get_val(row, "RelationshipSatisfaction", 3)),
                "work_life_balance": int(get_val(row, "WorkLifeBalance", 3)),
                "performance_rating": int(get_val(row, "PerformanceRating", 3)),
                "education": int(get_val(row, "Education", 3)),
                "education_field": get_val(row, "EducationField", "Medical"),
                "total_working_years": int(get_val(row, "TotalWorkingYears", 5)),
                "training_times_last_year": int(get_val(row, "TrainingTimesLastYear", 2)),
                "years_at_company": int(get_val(row, "YearsAtCompany", 3)),
                "years_in_current_role": int(get_val(row, "YearsInCurrentRole", 2)),
                "years_since_last_promotion": int(get_val(row, "YearsSinceLastPromotion", 1)),
                "years_with_curr_manager": int(get_val(row, "YearsWithCurrManager", 2)),
                "is_active": False if str(get_val(row, "Attrition", "")).strip().lower() == "yes" else True
            }

            emp_obj = Employee(**domain_data)
            employees_to_import.append(emp_obj)
            seen_employee_numbers.add(emp_number)

        except Exception as exc:
            errors.append({"row": idx, "error": f"Parsing failed: {str(exc)}"})

    if employees_to_import:
        db.add_all(employees_to_import)
        db.commit()
        success_count = len(employees_to_import)

    return {"success_count": success_count, "errors": errors}
