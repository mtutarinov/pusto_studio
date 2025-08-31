from sqlalchemy import Column, Integer, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.schema import UniqueConstraint

from main_app.core.database import Base
from main_app.models.player import Player
from main_app.models.level import Level

class PlayerLevel(Base):
    """
       Database model tracking player progress through game levels.

       Represents the relationship between players and levels, storing information
       about completion status, scores, and timestamps for each level attempt.

       Attributes:
           id (int): Unique identifier for the player-level record
           player_id (int): Foreign key referencing the player
           level_id (int): Foreign key referencing the level
           completed (datetime): Timestamp of when the level was completed
           is_completed (bool): Boolean flag indicating completion status (default: False)
           score (int): Player's score for this level attempt (default: 0)

       Relationships:
           player: Connection to the player who attempted the level
           level: Connection to the level being attempted
       """
    __tablename__ = 'player_levels'

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(
        Integer,
        ForeignKey('players.id'),
        nullable=False
    )
    level_id = Column(
        Integer,
        ForeignKey('levels.id'),
        nullable=False
    )
    __table_args__ = (
        UniqueConstraint('player_id', 'level_id', name='uniq_player_level'),
    )
    completed = Column(DateTime, nullable=True)
    is_completed = Column(Boolean, default=False)
    score = Column(Integer, default=0)
    player = relationship(
        'Player',
        back_populates='player_levels'
    )
    level = relationship(
        'Level',
        back_populates='player_levels'
    )