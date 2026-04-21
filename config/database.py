# config/database.py

from motor.motor_asyncio import AsyncIOMotorClient
from config.setting import settings

class Database:
    client: AsyncIOMotorClient = None
    
db = Database()

async def connect_db():
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    print("MongoDB connected ✅")

async def disconnect_db():
    db.client.close()
    print("MongoDB disconnected ✅")

def get_database():
    return db.client[settings.MONGODB_DB_NAME]