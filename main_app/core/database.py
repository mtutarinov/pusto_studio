from typing import AsyncGenerator, Annotated

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from fastapi import Depends

from main_app.core.config import settings

class Base(DeclarativeBase):
    pass


engine = create_async_engine(settings.DB_URL)

async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session


CurrentAsyncSession = Annotated[AsyncSession, Depends(get_session)]