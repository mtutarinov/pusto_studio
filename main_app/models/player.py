from sqlalchemy import Column, String, DateTime, Integer, func
from sqlalchemy.orm import relationship

from main_app.core.database import Base
from main_app.models.boost import Boost

class Player(Base):
    """
        Database model representing game players.

        Stores essential information about users including their credentials,
        activity history, and game statistics. Manages relationships with boosts,
        level progress, and earned prizes.

        Attributes:
            player_id (int): Unique identifier for the player
            username (str): Unique player username (indexed for fast lookups)
            registration_date (datetime): Date and time of account creation
            first_login_date (datetime): Date and time of first login
            score (int): Player's total score in the game
            last_login_date (datetime): Date and time of last login

        Relationships:
            boosts: Connection to player's boosts
            player_levels: Connection to player's level progress
            level_prizes: Connection to prizes earned by the player
        """
    __tablename__ = 'players'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    registration_date =Column(DateTime, default=func.now())
    first_login_date = Column(DateTime)
    score = Column(Integer)
    last_login_date = Column(DateTime)

    boosts = relationship(
        'Boost',
        back_populates='player',
        cascade='all, delete-orphan'
    )

    player_levels = relationship(
        'PlayerLevel',
        back_populates='player',
        cascade='all, delete-orphan'
    )

    level_prizes = relationship(
        'LevelPrize',
        back_populates='player',
        cascade='all, delete-orphan'
    )