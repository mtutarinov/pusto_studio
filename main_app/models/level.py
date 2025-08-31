from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import relationship

from main_app.core.database import Base


class Level(Base):
    """
        Database model representing game levels.

        Stores information about individual levels in the game, including their titles and order.
        Manages relationships with player progress and associated prizes.

        Attributes:
            id (int): Unique identifier for the level
            title (str): Level name or description (max 100 characters)
            order (int): Numerical order of the level in the game (default is 0)

        Relationships:
            player_levels: Connection to player progress through PlayerLevel model
            level_prizes: Connection to prizes awarded for completing the level
        """

    __tablename__ = "levels"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    order = Column(Integer, default=0)

    player_levels = relationship(
        'PlayerLevel',
        back_populates='level',
        cascade='all, delete-orphan'
    )

    level_prizes = relationship(
        'LevelPrize',
        back_populates='level',
        cascade='all, delete-orphan'
    )