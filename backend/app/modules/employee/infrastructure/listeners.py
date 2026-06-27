import logging
from sqlalchemy import event, select
from sqlalchemy.orm import Session
from app.modules.employee.infrastructure.db_models import Employee
from app.modules.analytics.domain.preprocessors import PreprocessingPipeline
from app.modules.analytics.infrastructure.db_models import EmployeeFeatures

logger = logging.getLogger("app.employee.listeners")


def sync_employee_features(session: Session, employee: Employee) -> None:
    """
    Core function that extracts features from an Employee record and updates
    the corresponding row in the Feature Store. Runs inside the active transaction.
    """
    try:
        # Preprocess features
        feature_dict = PreprocessingPipeline.process_record(employee)
        
        # Look for existing record in Feature Store
        stmt = select(EmployeeFeatures).where(EmployeeFeatures.employee_id == employee.id)
        db_features = session.execute(stmt).scalar_one_or_none()

        if db_features:
            # Update existing features
            for key, val in feature_dict.items():
                setattr(db_features, key, val)
            logger.debug(f"Automatically updated features for employee ID: {employee.id}")
        else:
            # Insert new features
            db_features = EmployeeFeatures(**feature_dict)
            session.add(db_features)
            logger.debug(f"Automatically generated features for employee ID: {employee.id}")
            
    except Exception as exc:
        logger.error(
            f"Failed to automatically generate features for employee ID {employee.id}",
            exc_info=exc
        )
        # We do not raise the exception here to prevent blocking employee saves
        # if the feature store encounters transient errors (fault tolerance)


@event.listens_for(Employee, "after_insert")
def on_employee_insert(mapper, connection, target: Employee):
    """
    SQLAlchemy listener called after an Employee record is inserted.
    """
    session = Session.object_session(target)
    if session:
        sync_employee_features(session, target)


@event.listens_for(Employee, "after_update")
def on_employee_update(mapper, connection, target: Employee):
    """
    SQLAlchemy listener called after an Employee record is updated.
    """
    session = Session.object_session(target)
    if session:
        sync_employee_features(session, target)
