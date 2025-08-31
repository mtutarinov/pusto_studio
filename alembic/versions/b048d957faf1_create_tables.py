"""create tables

Revision ID: b048d957faf1
Revises: 
Create Date: 2025-08-29 21:00:50.605558

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'b048d957faf1'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        'players',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('username', sa.String, unique=True, index=True),
        sa.Column('registration_date', postgresql.TIMESTAMP, server_default=sa.text('now()')),
        sa.Column('first_login_date', postgresql.TIMESTAMP),
        sa.Column('score', sa.Integer),
        sa.Column('last_login_date', postgresql.TIMESTAMP)
    )

    op.create_table(
        'boosts',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('player_id', sa.Integer, sa.ForeignKey('players.id'), nullable=False),
        sa.Column('amount', sa.Integer, default=0),
        sa.Column('type', sa.String)
    )

    op.create_table(
        'levels',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('title', sa.String(100), nullable=False),
        sa.Column('order', sa.Integer, default=0)
    )

    op.create_table(
        'prizes',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('title', sa.String, nullable=False)
    )

    op.create_table(
        'level_prizes',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('player_id', sa.Integer, sa.ForeignKey('players.id'), nullable=False),
        sa.Column('level_id', sa.Integer, sa.ForeignKey('levels.id'), nullable=False),
        sa.Column('prize_id', sa.Integer, sa.ForeignKey('prizes.id'), nullable=False),
        sa.Column('received', postgresql.TIMESTAMP, nullable=False),
        sa.UniqueConstraint('player_id', 'level_id', name='uix_player_level')
    )

    op.create_table(
        'player_levels',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('player_id', sa.Integer, sa.ForeignKey('players.id'), nullable=False),
        sa.Column('level_id', sa.Integer, sa.ForeignKey('levels.id'), nullable=False),
        sa.Column('completed', postgresql.TIMESTAMP, nullable=True),
        sa.Column('is_completed', sa.Boolean, default=False),
        sa.Column('score', sa.Integer, default=0),
        sa.UniqueConstraint('player_id', 'level_id', name='uniq_player_level')
    )



def downgrade():
    op.drop_table('level_prizes')
    op.drop_table('player_levels')
    op.drop_table('prizes')
    op.drop_table('levels')
    op.drop_table('boosts')
    op.drop_table('players')
