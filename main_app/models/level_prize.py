from sqlalchemy import Column, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from sqlalchemy.schema import UniqueConstraint

from main_app.core.database import Base
from main_app.models.prize import Prize
from main_app.models.player import Player
from main_app.models.level import Level

class LevelPrize(Base):
    """
        Database model representing player's level completion rewards.

        This model serves as a many-to-many relationship between players, levels, and prizes,
        storing information about rewards earned by players for completing specific levels.

        Key features:
        - Tracks which player received which prize for completing a particular level
        - Ensures uniqueness of player-level combinations
        - Records exact timestamp of prize receipt
        - Maintains relationships with Player, Level, and PrizeDB models

        Attributes:
            id (int): Unique identifier for the record
            player_id (int): Foreign key to the player who received the prize
            level_id (int): Foreign key to the completed level
            prize_id (int): Foreign key to the awarded prize
            received (datetime): Timestamp of when the prize was received
        """
    __tablename__ = 'level_prizes'

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    level_id = Column(Integer, ForeignKey('levels.id'), nullable=False)
    prize_id = Column(Integer, ForeignKey('prizes.id'), nullable=False)
    received = Column(DateTime, default=func.now())

    __table_args__ = (
        UniqueConstraint('player_id', 'level_id', name='uix_player_level'),
    )

    player = relationship(
        'Player',
        back_populates='level_prizes'
    )

    level = relationship(
        'Level',
        back_populates='level_prizes'
    )

    prize = relationship(
        'Prize',
        back_populates='level_prizes'
    )