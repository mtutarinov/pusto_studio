from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from main_app.core.database import Base


class Prize(Base):
    """
        Database model representing in-game prizes.

        Stores information about available prizes that can be awarded to players
        for completing levels or achieving certain milestones in the game.

        Attributes:
            id (int): Unique identifier for the prize
            title (str): Name or description of the prize (required field)

        Relationships:
            level_prizes: Connection to records of awarded prizes through LevelPrize model
        """
    __tablename__ = "prizes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)

    level_prizes = relationship(
        'LevelPrize',
        back_populates='prize',
        cascade='all, delete-orphan'
    )