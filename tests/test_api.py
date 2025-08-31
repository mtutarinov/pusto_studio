from datetime import datetime, timezone

import pytest
from unittest.mock import AsyncMock, patch
from sqlalchemy.exc import SQLAlchemyError

from main_app.models.level_prize import LevelPrize
from main_app.repositories.player_level import PlayerLevelRepository

class TestLevelRewardAPI:

    @pytest.mark.asyncio
    async def test_reward_assign_success(
        self,
        client,
        test_player_level_complete,
        test_player_level_reward_data,
    ):
        response = await client.post(
            "/api/v1/reward/assign/",
            json=test_player_level_reward_data.model_dump()
        )
        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_reward_assign_forbidden_not_complete(
            self,
            client,
            test_player_level_not_complete,
            test_player_level_reward_data_not_complete,
    ):
        response = await client.post(
            "/api/v1/reward/assign/",
            json=test_player_level_reward_data_not_complete.model_dump()
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_reward_assign_forbidden_issue_reward(
            self,
            db_session,
            client,
            test_player,
            test_level,
            test_prize,
            test_player_level_complete,
            test_player_level_reward_data,
    ):
        now_utc = datetime.now(timezone.utc)
        naive_datetime = now_utc.replace(tzinfo=None)
        level_prize = LevelPrize(
            player_id=test_player.id,
            level_id=test_level.id,
            prize_id=test_prize.id,
            received=naive_datetime
        )
        db_session.add(level_prize)
        await db_session.commit()
        response = await client.post(
            "/api/v1/reward/assign/",
            json=test_player_level_reward_data.model_dump()
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_reward_assign_internal_server_error(
            self,
            client,
            test_player_level_complete,
            test_player_level_reward_data,
    ):
        with patch.object(PlayerLevelRepository, "get_by_filters", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = SQLAlchemyError("DB is down")
            response = await client.post(
                "/api/v1/reward/assign/",
                json=test_player_level_reward_data.model_dump()
            )
        assert response.status_code == 500

    @pytest.mark.asyncio
    async def test_export_to_csv_success(self, client):
        # Создаем валидные тестовые данные
        test_data = {
            "file_name": "test_export.csv"  # Убедитесь, что расширение .csv
        }

        # Проверяем URL согласно определению в контроллере
        response = await client.post(
            "/api/v1/reward/export/csv/",  # Убрали лишний слеш в конце
            json=test_data
        )

        # Проверяем статус ответа
        assert response.status_code == 201

        # Проверяем содержимое ответа
        response_data = response.json()
        assert response_data["status"] == "success"
        assert response_data["message"] == "Export task initiated"
        assert response_data["file_name"] == test_data["file_name"]

        # Дополнительно можно добавить проверки:
        # - существование файла после экспорта
        # - корректность данных в файле

