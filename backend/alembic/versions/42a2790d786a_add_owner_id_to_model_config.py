"""add_owner_id_to_model_config

Revision ID: 42a2790d786a
Revises: 552dd5dd450a
Create Date: 2026-06-03 19:16:59.683968

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '42a2790d786a'
down_revision: Union[str, Sequence[str], None] = '552dd5dd450a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('model_configs') as batch_op:
        batch_op.add_column(sa.Column('owner_id', sa.String(length=36), nullable=True))
        batch_op.create_foreign_key('fk_model_configs_owner_id', 'users', ['owner_id'], ['id'])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('model_configs') as batch_op:
        batch_op.drop_constraint('fk_model_configs_owner_id', type_='foreignkey')
        batch_op.drop_column('owner_id')
