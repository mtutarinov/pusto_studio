from pydantic import BaseModel

class PlayerLevelRewardRequest(BaseModel):

    player_id: int
    level_id: int
    prize_id: int

class ExportDataRequest(BaseModel):
    file_name: str