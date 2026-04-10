from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Add shared and package paths
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from shared.logging import setup_logging
from routes.auth import router as auth_router
from routes.clients import router as clients_router
from routes.reports import router as reports_router

logger = setup_logging()

app = FastAPI(title="Cybersecurity Admin API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, tags=["auth"])
app.include_router(clients_router, prefix="", tags=["clients"])
app.include_router(reports_router, prefix="", tags=["reports"])

from mangum import Mangum
handler = Mangum(app)