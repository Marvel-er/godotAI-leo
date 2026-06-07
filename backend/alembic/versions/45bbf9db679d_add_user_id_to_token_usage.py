"""add_user_id_to_token_usage

Revision ID: 45bbf9db679d
Revises: 42a2790d786a
Create Date: 2026-06-03 20:25:53.112513

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '45bbf9db679d'
down_revision: Union[str, Sequence[str], None] = '42a2790d786a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('token_usage') as batch_op:
        batch_op.add_column(sa.Column('user_id', sa.String(length=36), nullable=True))
        batch_op.create_foreign_key('fk_token_usage_user_id', 'users', ['user_id'], ['id'])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('token_usage') as batch_op:
        batch_op.drop_constraint('fk_token_usage_user_id', type_='foreignkey')
        batch_op.drop_column('user_id')
