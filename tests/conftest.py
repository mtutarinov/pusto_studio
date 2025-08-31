import asyncio
from datetime import datetime, timezone

import pytest
from redis.asyncio import Redis
import pytest_asyncio
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.sql import text
from alembic import command
from alembic.config import Config
from unittest.mock import MagicMock

from main_app.api.level_reward import level_reward
from main_app.core.database import Base, get_session
from main_app.core.config import settings
from main_app.models.player import Player
from main_app.models.level import Level
from main_app.models.prize import Prize
from main_app.models.player_level import PlayerLevel
from main_app.schemas.base import PlayerLevelRewardRequest, ExportDataRequest

TEST_DB_URL = f"postgresql+asyncpg://{settings.DB_USER}:{settings.DB_PASSWORD}@localhost:{settings.DB_PORT}/db_test"

def run_migrations_sync():
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", TEST_DB_URL)
    command.upgrade(alembic_cfg, "head")


@pytest.fixture(scope="session", autouse=True)
def test_database_apply_migrations():
    run_migrations_sync()


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    try:
        yield loop
    finally:
        loop.close()


@pytest_asyncio.fixture()
async def db_engine():
    engine = create_async_engine(TEST_DB_URL, poolclass=None)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture()
async def db_session(db_engine):
    async_session_maker = async_sessionmaker(
        db_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session_maker() as session:
        yield session
        await session.rollback()
        await session.close()


@pytest_asyncio.fixture(autouse=True)
async def clean_tables(db_engine):
    async with db_engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(
                text(f'TRUNCATE TABLE "{table.name}" RESTART IDENTITY CASCADE;')
            )


def create_test_app(db_session) -> FastAPI:
    app = FastAPI()
    app.include_router(level_reward)

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_session] = override_get_db
    return app


@pytest_asyncio.fixture(loop_scope="function")
async def client(db_session):
    app = create_test_app(db_session)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest_asyncio.fixture
async def test_player(db_session):
    now_utc = datetime.now(timezone.utc)
    naive_datetime = now_utc.replace(tzinfo=None)

    player = Player(
        username='test',
        registration_date=naive_datetime,
        first_login_date=naive_datetime,
        score=0,
        last_login_date=naive_datetime
    )
    db_session.add(player)
    await db_session.commit()
    return player

@pytest_asyncio.fixture
async def test_player_not_complete(db_session):
    now_utc = datetime.now(timezone.utc)
    naive_datetime = now_utc.replace(tzinfo=None)

    player = Player(
        username='test_not_complete',
        registration_date=naive_datetime,
        first_login_date=naive_datetime,
        score=0,
        last_login_date=naive_datetime
    )
    db_session.add(player)
    await db_session.commit()
    return player

@pytest_asyncio.fixture
async def test_level(db_session):
    level = Level(
        title='test',
        order=0,
    )
    db_session.add(level)
    await db_session.commit()
    return level

@pytest_asyncio.fixture
async def test_level_not_complete(db_session):
    level = Level(
        title='test',
        order=0,
    )
    db_session.add(level)
    await db_session.commit()
    return level

@pytest_asyncio.fixture
async def test_prize(db_session):
    prize = Prize(
        title='test',
    )
    db_session.add(prize)
    await db_session.commit()
    return prize

@pytest_asyncio.fixture
async def test_player_level_complete(db_session, test_player, test_level):
    now_utc = datetime.now(timezone.utc)
    naive_datetime = now_utc.replace(tzinfo=None)
    player_level_complete = PlayerLevel(
        player_id=test_player.id,
        level_id=test_level.id,
        completed=naive_datetime,
        is_completed=True,
        score=10,
    )
    db_session.add(player_level_complete)
    await db_session.commit()
    return player_level_complete

@pytest_asyncio.fixture
async def test_player_level_not_complete(db_session, test_player_not_complete, test_level_not_complete):
    player_level_not_complete = PlayerLevel(
        player_id=test_player_not_complete.id,
        level_id=test_level_not_complete.id,
        is_completed=False,
        score=0,
    )
    db_session.add(player_level_not_complete)
    await db_session.commit()
    return player_level_not_complete

@pytest_asyncio.fixture
async def test_player_level_reward_data_not_complete(test_player_not_complete, test_level_not_complete, test_prize):
    return PlayerLevelRewardRequest(
        player_id=test_player_not_complete.id,
        level_id=test_level_not_complete.id,
        prize_id=test_prize.id
    )

@pytest_asyncio.fixture
async def test_player_level_reward_data(test_player, test_level, test_prize):
    return PlayerLevelRewardRequest(
        player_id=test_player.id,
        level_id=test_level.id,
        prize_id=test_prize.id
    )

@pytest_asyncio.fixture
async def test_file_name():
    data = ExportDataRequest(file_name='test.csv')
    return data.model_dump()

@pytest.fixture(scope="session")
async def redis_client():
    try:
        client = await Redis(
            host="localhost",
            port=6379,
            db=1
        )
        # Проверяем подключение
        await client.ping()
        yield client
        await client.close()
    except Exception as e:
        mock_redis = MagicMock()
        mock_redis.ping.return_value = True
        yield mock_redis

@pytest.fixture
async def mock_redis(mocker, redis_client):
    mocker.patch('your_module.Redis', return_value=redis_client)

@pytest.fixture(autouse=True)
async def clear_redis(redis_client):
    yield
    await redis_client.flushdb()