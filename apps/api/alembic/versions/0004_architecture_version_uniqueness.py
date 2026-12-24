"""architecture version uniqueness

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-23 22:47:01.429427
"""
from alembic import op
import sqlalchemy as sa


revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('architecture_versions', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_architecture_versions_project_number', ['project_id', 'version_number'])



def downgrade() -> None:
    with op.batch_alter_table('architecture_versions', schema=None) as batch_op:
        batch_op.drop_constraint('uq_architecture_versions_project_number', type_='unique')

