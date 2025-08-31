from fastapi import FastAPI

from main_app.api.level_reward import level_reward

app = FastAPI()

app.include_router(level_reward)
