from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from main_app.repositories.base import ModelRepository
from main_app.models.level_prize import LevelPrize

class LevelPrizeRepository(ModelRepository):
    """
    Repository for managing level prizes and their distribution to players.
    Handles operations related to player-level prize records.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize repository with database session.

        :param session: Async database session
        """
        super().__init__(session, LevelPrize)

    async def get_by_filters(
        self,
        player_id: int,
        level_id: int,
    ) -> LevelPrize | None:
        """
        Retrieve prize record for specific player and level.

        :param player_id: Player identifier
        :param level_id: Level identifier
        :return: LevelPrize instance if found, otherwise None
        :raises SQLAlchemyError: If database error occurs
        """
        try:
            query = (
                select(self.model)
                .where(
                    self.model.player_id == player_id,
                    self.model.level_id == level_id,
                )
            )
            result = await self.session.execute(query)
            instance = result.scalar_one_or_none()
            if instance:
                self.logger.info(f"LevelPrize found for player {player_id} and level {level_id}")
            else:
                self.logger.info(f"LevelPrize not found for player {player_id} and level {level_id}")
            return instance
        except SQLAlchemyError as e:
            self.logger.error(f"Error while searching for LevelPrize: {str(e)}")
            raise
