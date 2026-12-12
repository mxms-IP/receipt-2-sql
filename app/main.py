# app/main.py

from contextlib import asynccontextmanager

from fastapi import FastAPI
from slowapi.extension import _rate_limit_exceeded_handler
from app.api.routes.expense_api import router
from app.api.routes.human_in_loop_api import review_router
from app.api.routes.analytics_api import analytics_router
from app.core import limiter
from app.core.database import Base, engine
from slowapi.errors import RateLimitExceeded

app = FastAPI(
    title="AI Expense Tracker",
    version="0.1.0",
 
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(router)
app.include_router(review_router)
app.include_router(analytics_router)

@app.get("/home")
def home():
    return {"message": "AI Expense Tracker is running"}

@app.get("/health")
def health():
    return {"status": "ok"}