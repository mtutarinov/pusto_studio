from typing import List, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from main_app.repositories.base import ModelRepository
from main_app.models.player_level import PlayerLevel
from main_app.models.level import Level
from main_app.models.level_prize import LevelPrize

class PlayerLevelRepository(ModelRepository):
    """
    Repository class for managing PlayerLevel entities.
    Handles CRUD operations and specific queries for player-level progress.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize repository with database session.

        :param session: Async database session
        """
        super().__init__(session, PlayerLevel)

    async def get_by_filters(
            self,
            player_id: int,
            level_id: int,
            is_completed: bool
    ) -> PlayerLevel | None:
        """
        Retrieve PlayerLevel record by specified filters.

        :param player_id: ID of the player
        :param level_id: ID of the level
        :param is_completed: Completion status flag (default: True)
        :return: PlayerLevel instance if found, otherwise None
        :raises SQLAlchemyError: If database error occurs
        """
        try:
            query = (
                select(self.model)
                .where(
                    self.model.player_id == player_id,
                    self.model.level_id == level_id,
                    self.model.is_completed == is_completed
                )
            )
            result = await self.session.execute(query)
            instance = result.scalar_one_or_none()
            if instance:
                self.logger.info(f"PlayerLevel found for player {player_id} and level {level_id}")
            else:
                self.logger.info(f"PlayerLevel not found for player {player_id} and level {level_id}")
            return instance
        except SQLAlchemyError as e:
            self.logger.error(f"Error while searching for PlayerLevel: {str(e)}")
            raise

    async def export_player_level_data(self) -> List[Tuple]:
        """
        Exports comprehensive data about player levels including completion status and prize information.

        :return: List of tuples containing player and level data
        :raises SQLAlchemyError: If database error occurs
        """
        try:
            query = (
                select(
                    self.model.player_id,
                    Level.title,
                    self.model.is_completed,
                    LevelPrize.id.label('prize_id'),
                    LevelPrize.received
                )
                .select_from(PlayerLevel)  # Основная таблица
                .join(Level, self.model.level_id == Level.id)
                .outerjoin(LevelPrize,
                           (LevelPrize.player_id == self.model.player_id) &
                           (LevelPrize.level_id == self.model.level_id))
            )
            result = await self.session.execute(query)
            data = result.fetchall()
            self.logger.info(f"Exported {len(data)} records of player level data")
            return data
        except SQLAlchemyError as e:
            self.logger.error(f"Error during data export: {str(e)}")
            raise


