from sqlalchemy.ext.asyncio import AsyncSession

from main_app.repositories.player_level import PlayerLevelRepository
from main_app.repositories.level_prize import LevelPrizeRepository
from main_app.core.logger import get_logger


class UnitOfWork:
    """
        Unit of Work pattern implementation for database operations.
    """

    def __init__(self, session: AsyncSession) -> None:
        """
            Initialize Unit of Work with database session.
            :param session: Async database session
        """
        self.logger = get_logger(__name__)
        self.session = session

    async def __aenter__(self) -> None:
        """
            Enter async context manager and initialize repositories.
        """
        self.player_level_repo = PlayerLevelRepository(self.session)
        self.level_prize_repo = LevelPrizeRepository(self.session)


    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """
            Exit async context manager, handle commit/rollback and close session.
            :param exc_type: Exception type
            :param exc_val: Exception value
            :param exc_tb: Exception traceback
        """
        try:
            if exc_type:
                self.logger.error('Exception in code. Session rollback.')
                await self.session.rollback()
            else:
                self.logger.info('Not exception in code. Session commit.')
                await self.session.commit()
        except Exception as e:
            self.logger.info(f"Error during session commit/rollback: {e}.")
        finally:
            await self.session.close()
            self.logger.info('Session close.')