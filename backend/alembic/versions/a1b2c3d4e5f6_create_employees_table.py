"""create employees table

Revision ID: a1b2c3d4e5f6
Revises: 
Create Date: 2026-06-27 20:15:30.123456

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create the employees table
    op.create_table(
        'employees',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('employee_number', sa.Integer(), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=150), nullable=False),
        
        # Demographics
        sa.Column('age', sa.Integer(), nullable=False),
        sa.Column('gender', sa.String(length=50), nullable=False),
        sa.Column('marital_status', sa.String(length=50), nullable=False),
        
        # Work Metrics
        sa.Column('department', sa.String(length=100), nullable=False),
        sa.Column('job_role', sa.String(length=100), nullable=False),
        sa.Column('job_level', sa.Integer(), nullable=False),
        sa.Column('business_travel', sa.String(length=50), nullable=False),
        sa.Column('distance_from_home', sa.Integer(), nullable=False),
        sa.Column('over_time', sa.String(length=10), nullable=False),
        sa.Column('standard_hours', sa.Integer(), nullable=False),
        
        # Compensation & History
        sa.Column('monthly_income', sa.Float(), nullable=False),
        sa.Column('monthly_rate', sa.Integer(), nullable=False),
        sa.Column('hourly_rate', sa.Integer(), nullable=False),
        sa.Column('daily_rate', sa.Integer(), nullable=False),
        sa.Column('percent_salary_hike', sa.Integer(), nullable=False),
        sa.Column('num_companies_worked', sa.Integer(), nullable=False),
        sa.Column('stock_option_level', sa.Integer(), nullable=False),
        
        # Engagement & Performance
        sa.Column('job_involvement', sa.Integer(), nullable=False),
        sa.Column('job_satisfaction', sa.Integer(), nullable=False),
        sa.Column('environment_satisfaction', sa.Integer(), nullable=False),
        sa.Column('relationship_satisfaction', sa.Integer(), nullable=False),
        sa.Column('work_life_balance', sa.Integer(), nullable=False),
        sa.Column('performance_rating', sa.Integer(), nullable=False),
        
        # Education
        sa.Column('education', sa.Integer(), nullable=False),
        sa.Column('education_field', sa.String(length=100), nullable=False),
        
        # Tenure
        sa.Column('total_working_years', sa.Integer(), nullable=False),
        sa.Column('training_times_last_year', sa.Integer(), nullable=False),
        sa.Column('years_at_company', sa.Integer(), nullable=False),
        sa.Column('years_in_current_role', sa.Integer(), nullable=False),
        sa.Column('years_since_last_promotion', sa.Integer(), nullable=False),
        sa.Column('years_with_curr_manager', sa.Integer(), nullable=False),
        
        # Soft Delete Support
        sa.Column('is_active', sa.Boolean(), nullable=False),
        
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes and unique constraints
    op.create_index(op.f('ix_employees_id'), 'employees', ['id'], unique=False)
    op.create_index(op.f('ix_employees_employee_number'), 'employees', ['employee_number'], unique=True)
    op.create_index(op.f('ix_employees_email'), 'employees', ['email'], unique=True)


def downgrade() -> None:
    # Drop indexes and drop the table
    op.drop_index(op.f('ix_employees_email'), table_name='employees')
    op.drop_index(op.f('ix_employees_employee_number'), table_name='employees')
    op.drop_index(op.f('ix_employees_id'), table_name='employees')
    op.drop_table('employees')
