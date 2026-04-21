from fastapi import FastAPI
from routes.rag_routes import router
from config.database import connect_db, disconnect_db

import sys
import pysqlite3

sys.modules["sqlite3"] = pysqlite3
app = FastAPI()
@app.on_event("startup")
async def startup():
    await connect_db()

@app.on_event("shutdown")
async def shutdown():
    await disconnect_db()

app.include_router(router)

