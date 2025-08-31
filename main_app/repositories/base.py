from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.exc import SQLAlchemyError

from main_app.core.logger import get_logger


class ModelRepository:
    """
        Base repository class for database operations.
    """
    def __init__(self, session: AsyncSession, model) -> None:
        """
            Initialize repository with session and model.
            :param session: Database session
            :param model: SQLAlchemy model class
        """
        self.session = session
        self.logger = get_logger(__name__)
        self.model = model

    async def create(self, data: dict) -> Any:
        """
            Create a new instance of the model.
            :param data: Dictionary with instance data
            :return: Created instance
            :raises SQLAlchemyError: If creation fails
        """
        self.logger.info("Starting create instance.")
        try:
            self.model(**data)
            self.logger.info(f"Instance successfully created.")
        except SQLAlchemyError as e:
            self.logger.error(f"Error on instance create: {e}")
            raise