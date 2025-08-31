from fastapi import Depends, status
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from fastapi.routing import APIRouter
from sqlalchemy.exc import SQLAlchemyError

from main_app.core.dependencies import get_level_reward_service
from main_app.schemas.base import PlayerLevelRewardRequest, ExportDataRequest
from main_app.services.level_reward import LevelRewardService
from main_app.tasks import load_data_to_csv

level_reward = APIRouter(prefix="/api/v1/reward")


@level_reward.post("/assign/")
async def reward_assign(
        player_level_reward: PlayerLevelRewardRequest,
        level_reward_services: LevelRewardService = Depends(get_level_reward_service)
) -> JSONResponse:
    """
    Assigns a reward to a player upon successful level completion.

    This endpoint processes the reward assignment request by verifying if the player
    has completed the specified level and if the reward has not been claimed yet.

    Args:
        player_level_reward (PlayerLevelReward): Data model containing player ID, level ID, and prize ID.
        level_reward_services (LevelRewardService): Dependency for reward service operations.

    Returns:
        JSONResponse: Success response with 201 status if reward is successfully assigned.

    Raises:
        HTTPException: 403 if level is not completed or reward is already claimed.
        HTTPException: 500 for internal server errors.
    """
    player_id = player_level_reward.player_id
    level_id = player_level_reward.level_id
    prize_id = player_level_reward.prize_id
    try:
        reward_status = await level_reward_services.issue_reward(player_id, level_id, prize_id)
        if not reward_status:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Level not completed or reward already claimed"
            )
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content=f"Reward successfully obtained by the user upon level completion"
        )
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error."
        )


@level_reward.post("/export/csv/")
async def trigger_export_task(
        file: ExportDataRequest,
        level_reward_services: LevelRewardService = Depends(get_level_reward_service)
):
    """
    Trigger CSV export task via Celery
    """
    if not file.file_name.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File name must have .csv extension")

    data = await level_reward_services.get_data()

    load_data_to_csv.delay(file.file_name, data)

    content = {
        "status": "success",
        "message": "Export task initiated",
        "file_name": file.file_name
    }
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=content
    )
