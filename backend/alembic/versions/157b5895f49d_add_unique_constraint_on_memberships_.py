"""add unique constraint on memberships user_id invite_code_str

Revision ID: 157b5895f49d
Revises: 45bbf9db679d
Create Date: 2026-06-03 23:50:12.174047

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '157b5895f49d'
down_revision: Union[str, Sequence[str], None] = '45bbf9db679d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('memberships') as batch_op:
        batch_op.create_unique_constraint('uq_user_invite_code', ['user_id', 'invite_code_str'])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('memberships') as batch_op:
        batch_op.drop_constraint('uq_user_invite_code', type_='unique')
