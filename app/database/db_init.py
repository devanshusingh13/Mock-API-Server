import asyncio
from app.database import db_model_v2
from app.database.db import engine, Base
from sqlalchemy.ext.asyncio import AsyncEngine

async def initialize_db():
    async with engine.begin() as conn:
        await conn.run_sync(db_model_v2.Base.metadata.create_all)

#if __name__ == "__main__":
#    asyncio.run(initialize_db())  