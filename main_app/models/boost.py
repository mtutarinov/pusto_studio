from sqlalchemy import Column, Integer, ForeignKey, String
from sqlalchemy.orm import relationship

from main_app.core.database import Base


class Boost(Base):
    """
    Database model for storing player boosts.

    Represents additional bonuses or enhancements that players can use in the game.
    Stores information about the type and amount of boost assigned to a player.

    Attributes:
        id (int): Unique identifier for the boost record
        player_id (int): Foreign key referencing the player who owns the boost
        amount (int): Quantity or strength of the boost (default is 0)
        type (str): Type of boost (e.g., 'speed', 'power', 'health')
    """
    __tablename__ = 'boosts'

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(
        Integer,
        ForeignKey('players.id'),
        nullable=False
    )
    amount = Column(Integer, default=0)
    type = Column(String)

    player = relationship(
        'Player',
        back_populates='boosts'
    )
