from fastapi import FastAPI
from routes.base import base_router
from routes.data import data_router
from motor.motor_asyncio import AsyncIOMotorClient
from helper.config import get_sittings

app = FastAPI()

@app.on_event("Stratup")
async def start_db_clint():
    sittings = get_sittings()

    app.mango_conn = AsyncIOMotorClient(sittings.MANGO_URL)
    app.db_clint = app.mango_conn[sittings.MANGO_DATABASE]

@app.on_event("Shutdown")
async def shutdown_db_clint():
    app.mango_conn.close()

app.include_router(base_router)
app.include_router(data_router)



