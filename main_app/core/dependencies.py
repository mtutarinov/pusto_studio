from fastapi import Depends

from main_app.core.database import CurrentAsyncSession
from main_app.utils.unitofwork import UnitOfWork
from main_app.services.level_reward import LevelRewardService

def get_unit_of_work(session: CurrentAsyncSession) -> UnitOfWork:
    return UnitOfWork(session)

def get_level_reward_service(unit_of_work: UnitOfWork = Depends(get_unit_of_work)) -> LevelRewardService:
    return LevelRewardService(unit_of_work)

