"""create employee_features table

Revision ID: b2c3d4e5f6a1
Revises: a1b2c3d4e5f6
Create Date: 2026-06-27 20:33:00.123456

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b2c3d4e5f6a1'
down_revision: Union[str, None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create the employee_features table
    op.create_table(
        'employee_features',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('employee_id', sa.UUID(), nullable=False),
        
        # Preprocessed Numeric Columns
        sa.Column('age', sa.Float(), nullable=False),
        sa.Column('distance_from_home', sa.Float(), nullable=False),
        sa.Column('monthly_income', sa.Float(), nullable=False),
        sa.Column('num_companies_worked', sa.Float(), nullable=False),
        sa.Column('percent_salary_hike', sa.Float(), nullable=False),
        sa.Column('performance_rating', sa.Float(), nullable=False),
        sa.Column('total_working_years', sa.Float(), nullable=False),
        sa.Column('training_times_last_year', sa.Float(), nullable=False),
        sa.Column('years_at_company', sa.Float(), nullable=False),
        sa.Column('years_in_current_role', sa.Float(), nullable=False),
        sa.Column('years_since_last_promotion', sa.Float(), nullable=False),
        sa.Column('years_with_curr_manager', sa.Float(), nullable=False),

        # Scale Values
        sa.Column('job_level', sa.Float(), nullable=False),
        sa.Column('job_involvement', sa.Float(), nullable=False),
        sa.Column('job_satisfaction', sa.Float(), nullable=False),
        sa.Column('environment_satisfaction', sa.Float(), nullable=False),
        sa.Column('relationship_satisfaction', sa.Float(), nullable=False),
        sa.Column('work_life_balance', sa.Float(), nullable=False),
        sa.Column('education', sa.Float(), nullable=False),
        sa.Column('standard_hours', sa.Float(), nullable=False),
        sa.Column('stock_option_level', sa.Float(), nullable=False),

        # Encodings
        sa.Column('business_travel_encoded', sa.Float(), nullable=False),
        sa.Column('gender_encoded', sa.Float(), nullable=False),
        sa.Column('over_time_encoded', sa.Float(), nullable=False),

        # One-hot: Marital Status
        sa.Column('marital_status_single', sa.Float(), nullable=False),
        sa.Column('marital_status_married', sa.Float(), nullable=False),
        sa.Column('marital_status_divorced', sa.Float(), nullable=False),

        # One-hot: Department
        sa.Column('department_sales', sa.Float(), nullable=False),
        sa.Column('department_research_development', sa.Float(), nullable=False),
        sa.Column('department_human_resources', sa.Float(), nullable=False),

        # One-hot: Education Field
        sa.Column('education_field_life_sciences', sa.Float(), nullable=False),
        sa.Column('education_field_medical', sa.Float(), nullable=False),
        sa.Column('education_field_marketing', sa.Float(), nullable=False),
        sa.Column('education_field_technical_degree', sa.Float(), nullable=False),
        sa.Column('education_field_human_resources', sa.Float(), nullable=False),
        sa.Column('education_field_other', sa.Float(), nullable=False),

        # One-hot: Job Role
        sa.Column('job_role_sales_executive', sa.Float(), nullable=False),
        sa.Column('job_role_research_scientist', sa.Float(), nullable=False),
        sa.Column('job_role_laboratory_technician', sa.Float(), nullable=False),
        sa.Column('job_role_manufacturing_director', sa.Float(), nullable=False),
        sa.Column('job_role_healthcare_representative', sa.Float(), nullable=False),
        sa.Column('job_role_manager', sa.Float(), nullable=False),
        sa.Column('job_role_sales_representative', sa.Float(), nullable=False),
        sa.Column('job_role_research_director', sa.Float(), nullable=False),
        sa.Column('job_role_human_resources', sa.Float(), nullable=False),

        # Derived Features
        sa.Column('income_to_age_ratio', sa.Float(), nullable=False),
        sa.Column('tenure_to_age_ratio', sa.Float(), nullable=False),
        sa.Column('years_since_last_promotion_ratio', sa.Float(), nullable=False),
        sa.Column('income_per_working_year', sa.Float(), nullable=False),
        sa.Column('years_in_current_role_ratio', sa.Float(), nullable=False),
        sa.Column('years_with_curr_manager_ratio', sa.Float(), nullable=False),

        # Version Tracking
        sa.Column('feature_version', sa.String(length=50), nullable=False),
        
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes and unique constraints
    op.create_index(op.f('ix_employee_features_id'), 'employee_features', ['id'], unique=False)
    op.create_index(op.f('ix_employee_features_employee_id'), 'employee_features', ['employee_id'], unique=True)


def downgrade() -> None:
    # Drop indexes and drop the table
    op.drop_index(op.f('ix_employee_features_employee_id'), table_name='employee_features')
    op.drop_index(op.f('ix_employee_features_id'), table_name='employee_features')
    op.drop_table('employee_features')
