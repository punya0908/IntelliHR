import csv
import io
from typing import List, Tuple, Dict, Any
from pydantic import ValidationError
from app.modules.employee.domain.models import EmployeeDomainModel
from app.modules.employee.domain.exceptions import DuplicateEmployeeException
from app.modules.employee.interfaces.repositories import IEmployeeRepository


class ImportEmployeesUseCase:
    """
    Business use case to parse a CSV file, validate rows against the
    Employee domain requirements, and bulk load them into the database.
    Supports standard IBM HR Analytics dataset columns.
    """
    def __init__(self, repository: IEmployeeRepository):
        self.repository = repository

    def execute(self, csv_content: str) -> Tuple[int, List[Dict[str, Any]]]:
        """
        Parses CSV, validates each line, and commits via bulk repository action.
        Returns a tuple of (successful_import_count, list_of_errors).
        """
        errors = []
        employees_to_import = []
        seen_employee_numbers = set()

        # Read CSV content
        csv_file = io.StringIO(csv_content.strip())
        reader = csv.DictReader(csv_file)

        if not reader.fieldnames:
            raise ValidationError("CSV file is empty or lacks headers.")

        # Normalize headers to lowercase to handle variations (e.g. "Age" vs "age")
        normalized_headers = {h.lower().replace("_", ""): h for h in reader.fieldnames}

        # Helper to extract value regardless of case/underscores
        def get_val(row: dict, key: str, default: Any = None) -> Any:
            norm_key = key.lower().replace("_", "")
            actual_header = normalized_headers.get(norm_key)
            if actual_header and row.get(actual_header) is not None:
                return row[actual_header].strip()
            return default

        for idx, row in enumerate(reader, start=2): # Start counting at row 2 (after header)
            try:
                # 1. Parse unique identifier (EmployeeNumber or EmployeeId)
                emp_num_str = get_val(row, "EmployeeNumber") or get_val(row, "EmployeeId")
                if not emp_num_str:
                    errors.append({
                        "row": idx,
                        "error": "Missing unique identifier 'EmployeeNumber' or 'EmployeeId'"
                    })
                    continue
                
                emp_number = int(emp_num_str)
                if emp_number in seen_employee_numbers:
                    errors.append({
                        "row": idx,
                        "error": f"Duplicate EmployeeNumber {emp_number} in CSV"
                    })
                    continue

                # 2. Check if already exists in DB
                existing = self.repository.get_by_employee_number(emp_number)
                if existing:
                    errors.append({
                        "row": idx,
                        "error": f"EmployeeNumber {emp_number} already exists in database"
                    })
                    continue

                # 3. Generate mock identity if missing (IBM dataset doesn't have names/emails)
                first_name = get_val(row, "FirstName") or "Employee"
                last_name = get_val(row, "LastName") or f"#{emp_number}"
                email = get_val(row, "Email") or f"emp_{emp_number}@intellihr.com"

                # 4. Map other columns with validation/casting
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


                # Construct Pydantic model to trigger type checks
                emp_domain = EmployeeDomainModel(**domain_data)
                employees_to_import.append(emp_domain)
                seen_employee_numbers.add(emp_number)

            except ValueError as val_err:
                errors.append({
                    "row": idx,
                    "error": f"Type parsing failure: {str(val_err)}"
                })
            except ValidationError as pydantic_err:
                errors.append({
                    "row": idx,
                    "error": f"Validation failure: {pydantic_err.errors()}"
                })
            except Exception as exc:
                errors.append({
                    "row": idx,
                    "error": f"Unexpected error: {str(exc)}"
                })

        # Save valid employees
        inserted_count = 0
        if employees_to_import:
            inserted_count = self.repository.bulk_add(employees_to_import)

        return inserted_count, errors
