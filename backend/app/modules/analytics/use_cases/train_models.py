import logging
from typing import Tuple, List
from app.modules.employee.interfaces.repositories import IEmployeeRepository
from app.modules.analytics.interfaces.repositories import IFeatureStoreRepository
from app.modules.analytics.interfaces.ml_service import IMlService
from app.modules.analytics.domain.ml_models import ModelMetrics

logger = logging.getLogger("app.analytics.use_cases.train")


class TrainModelsUseCase:
    """
    Orchestrates the offline model training pipeline.
    Loads data, maps targets, executes fits, compares classifiers,
    and registers the best model.
    """
    def __init__(
        self,
        employee_repo: IEmployeeRepository,
        feature_repo: IFeatureStoreRepository,
        ml_service: IMlService
    ):
        self.employee_repo = employee_repo
        self.feature_repo = feature_repo
        self.ml_service = ml_service

    def execute(self) -> Tuple[str, List[ModelMetrics]]:
        logger.info("Initializing ML training pipeline...")
        
        # Load all features
        # For simplicity, load all features from DB
        # To avoid scaling issues, load in pages or standard select
        # In a monolith, we can list features using list
        # Since IFeatureStoreRepository lists, let's implement list or fetch directly.
        # But we can query from repository.
        # Let's see: we list all employees (including inactive since we need ground truth attrition!).
        employees, total_employees = self.employee_repo.list(
            limit=5000, 
            include_inactive=True
        )
        
        if total_employees < 10:
            raise ValueError(
                "Training dataset too small. Import the IBM HR Analytics CSV or add "
                f"at least 10 employee records. Current count: {total_employees}"
            )

        X_records = []
        y_targets = []

        logger.info(f"Loaded {len(employees)} employee profiles. Fetching features...")

        for emp in employees:
            feat = self.feature_repo.get_by_employee_id(emp.id)
            if feat:
                # Convert feature domain model to raw dictionary
                feat_dict = feat.model_dump()
                # Target: Attrition = Yes (1) if employee is inactive/soft-deleted
                target = 0 if emp.is_active else 1
                
                X_records.append(feat_dict)
                y_targets.append(target)

        if len(X_records) < 10:
            raise ValueError(
                "Insufficient feature store rows found. Please rebuild "
                "the feature store before retraining models."
            )

        logger.info(f"Assembled X matrix size: {len(X_records)} rows. Triggering ML fit...")
        champion_name, metrics = self.ml_service.train_and_select_champion(X_records, y_targets)
        
        logger.info(f"Training completed successfully. Champion selected: {champion_name}")
        return champion_name, metrics
