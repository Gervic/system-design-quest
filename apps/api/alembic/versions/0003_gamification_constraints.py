"""gamification constraints

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-23 22:27:34.248290
"""
from alembic import op
import sqlalchemy as sa


revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('achievements', schema=None) as batch_op:
        batch_op.add_column(sa.Column('code', sa.String(length=50), nullable=True))
        batch_op.create_unique_constraint('uq_achievements_code', ['code'])

    with op.batch_alter_table('mission_progress', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_mission_progress_user_mission', ['user_id', 'mission_id'])

    with op.batch_alter_table('user_achievements', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_user_achievements_user_achievement', ['user_id', 'achievement_id'])



def downgrade() -> None:
    with op.batch_alter_table('user_achievements', schema=None) as batch_op:
        batch_op.drop_constraint('uq_user_achievements_user_achievement', type_='unique')

    with op.batch_alter_table('mission_progress', schema=None) as batch_op:
        batch_op.drop_constraint('uq_mission_progress_user_mission', type_='unique')

    with op.batch_alter_table('achievements', schema=None) as batch_op:
        batch_op.drop_constraint('uq_achievements_code', type_='unique')
        batch_op.drop_column('code')

