from sqlalchemy.exc import SQLAlchemyError

from main_app.core.logger import get_logger
from main_app.utils.unitofwork import UnitOfWork


class LevelRewardService:
    def __init__(self, uow: UnitOfWork) -> None:
        """
        Initializes the LevelRewardService with a Unit of Work instance.

        Args:
            uow (UnitOfWork): Unit of Work for database operations
        """
        self.logger = get_logger(__name__)
        self.uow = uow

    async def _is_level_completed(self, player_id: int, level_id: int) -> bool:
        """
        Checks if a specific level is completed by a player.

        Args:
            player_id (int): ID of the player
            level_id (int): ID of the level

        Returns:
            bool: True if level is completed, False otherwise

        Raises:
            SQLAlchemyError: If database error occurs
        """
        async with self.uow:
            try:
                player_level = await self.uow.player_level_repo.get_by_filters(player_id, level_id, True)
                if not player_level or not player_level.is_completed:
                    return False
                return True
            except SQLAlchemyError:
                raise

    async def _is_prize_awarded(self, player_id: int, level_id: int) -> bool:
        """
        Checks if a prize has already been awarded for a specific level.

        Args:
            player_id (int): ID of the player
            level_id (int): ID of the level

        Returns:
            bool: True if prize is awarded, False otherwise

        Raises:
            SQLAlchemyError: If database error occurs
        """
        async with self.uow:
            try:
                level_prize = await self.uow.level_prize_repo.get_by_filters(player_id, level_id)
                if level_prize:
                    return True
                return False
            except SQLAlchemyError:
                raise

    async def issue_reward(self, player_id: int, level_id: int, prize_id: int) -> bool:
        """
        Issues a reward to a player for completing a level.

        Args:
            player_id (int): ID of the player
            level_id (int): ID of the level
            prize_id (int): ID of the prize to award

        Returns:
            bool: True if reward was issued successfully, False otherwise

        Raises:
            SQLAlchemyError: If database error occurs
        """
        level_completed = await self._is_level_completed(player_id, level_id)
        if not level_completed:
            return False
        prize_awarded = await self._is_prize_awarded(player_id, level_id)
        if prize_awarded:
            return False
        async with self.uow:
            data = {
                "player_id": player_id,
                "level_id": level_id,
                "prize_id": prize_id
            }
            try:
                await self.uow.level_prize_repo.create(data)
                return True
            except SQLAlchemyError:
                raise

    async def get_data(self):
        async with self.uow:
            try:
                data = await self.uow.player_level_repo.export_player_level_data()
                return data
            except SQLAlchemyError:
                raise

