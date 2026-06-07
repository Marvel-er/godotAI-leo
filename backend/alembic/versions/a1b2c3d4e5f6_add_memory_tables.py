"""add conversation_summaries and user_memories tables

Revision ID: a1b2c3d4e5f6
Revises: 157b5895f49d
Create Date: 2026-06-04 01:00:00

三层记忆架构：
- conversation_summaries: 会话级记忆（自动摘要）
- user_memories: 用户长期记忆（偏好/事实/技能/项目）
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from datetime import datetime, timezone


revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = '157b5895f49d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table(None) as batch_op:
        # conversation_summaries
        if not _table_exists('conversation_summaries'):
            op.create_table(
                'conversation_summaries',
                sa.Column('id', sa.String(36), primary_key=True),
                sa.Column('conversation_id', sa.String(36), sa.ForeignKey('conversations.id'), index=True),
                sa.Column('summary_text', sa.Text(), nullable=False),
                sa.Column('key_topics', sa.JSON(), nullable=True),
                sa.Column('message_range_start', sa.Integer(), default=0),
                sa.Column('message_range_end', sa.Integer(), default=0),
                sa.Column('token_count', sa.Integer(), default=0),
                sa.Column('created_at', sa.DateTime(), default=lambda: datetime.now(timezone.utc)),
                sa.Column('updated_at', sa.DateTime(), default=lambda: datetime.now(timezone.utc)),
            )

        # user_memories
        if not _table_exists('user_memories'):
            op.create_table(
                'user_memories',
                sa.Column('id', sa.String(36), primary_key=True),
                sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), index=True),
                sa.Column('memory_type', sa.String(20), nullable=False),
                sa.Column('content', sa.Text(), nullable=False),
                sa.Column('importance', sa.Float(), default=0.5),
                sa.Column('access_count', sa.Integer(), default=0),
                sa.Column('last_accessed', sa.DateTime(), nullable=True),
                sa.Column('expires_at', sa.DateTime(), nullable=True),
                sa.Column('created_at', sa.DateTime(), default=lambda: datetime.now(timezone.utc)),
            )


def downgrade() -> None:
    with op.batch_alter_table(None) as batch_op:
        op.drop_table('user_memories')
        op.drop_table('conversation_summaries')


def _table_exists(name: str) -> bool:
    """SQLite safe table existence check"""
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    return name in inspector.get_table_names()
