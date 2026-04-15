from fastapi import FastAPI
from routes.rag_routes import router

import sys
import pysqlite3

sys.modules["sqlite3"] = pysqlite3
app = FastAPI()

app.include_router(router)

