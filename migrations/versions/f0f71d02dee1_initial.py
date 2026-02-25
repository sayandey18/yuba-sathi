"""initial

Revision ID: f0f71d02dee1
Revises: 
Create Date: 2026-02-25 16:23:26.010716

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f0f71d02dee1'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password', sa.String(length=255), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(
        op.f('ix_users_email'),
        'users',
        ['email'],
        unique=True
    )

    # Create forms table
    op.create_table(
        'forms',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('aadhaar_number', sa.LargeBinary(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('current_step', sa.Integer(), nullable=True),
        sa.Column('is_closed', sa.Boolean(), nullable=True),
        sa.Column('personal_details', sa.JSON(), nullable=True),
        sa.Column('contact_details', sa.JSON(), nullable=True),
        sa.Column('education_details', sa.JSON(), nullable=True),
        sa.Column('bank_details', sa.JSON(), nullable=True),
        sa.Column('documents', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('aadhaar_number')
    )
    op.create_index(
        op.f('ix_forms_user_id'),
        'forms',
        ['user_id'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f('ix_forms_user_id'), table_name='forms')
    op.drop_table('forms')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
