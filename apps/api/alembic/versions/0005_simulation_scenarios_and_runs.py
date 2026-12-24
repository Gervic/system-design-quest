"""simulation scenarios and runs

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-23 23:14:58.174044
"""
from alembic import op
import sqlalchemy as sa


revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('scenarios', schema=None) as batch_op:
        batch_op.add_column(sa.Column('slug', sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column('version', sa.Integer(), server_default='1', nullable=False))
        batch_op.create_unique_constraint('uq_scenarios_slug', ['slug'])

    with op.batch_alter_table('simulation_runs', schema=None) as batch_op:
        batch_op.add_column(sa.Column('input_hash', sa.String(length=64), nullable=True))
        batch_op.create_index(batch_op.f('ix_simulation_runs_input_hash'), ['input_hash'], unique=False)



def downgrade() -> None:
    with op.batch_alter_table('simulation_runs', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_simulation_runs_input_hash'))
        batch_op.drop_column('input_hash')

    with op.batch_alter_table('scenarios', schema=None) as batch_op:
        batch_op.drop_constraint('uq_scenarios_slug', type_='unique')
        batch_op.drop_column('version')
        batch_op.drop_column('slug')

