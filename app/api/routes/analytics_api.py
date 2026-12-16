



import logging
import uuid

from fastapi import APIRouter, Depends, Request
from app.core.config import get_settings
from app.core.limiter import limiter
from app.dependencies import get_db
from app.models.expense import ExpenseCategory
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date as DateType
from app.repositories.AnalyticsRepo import AnalyticsRepository


settings= get_settings()
logger = logging.getLogger(__name__)
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


@analytics_router.post("/filter_by_category/{category}")
@limiter.limit(settings.default_limit)
async def filter_by_category(request: Request, user_id: uuid.UUID, category: ExpenseCategory, db: AsyncSession = Depends(get_db)):
    
    db_expense= AnalyticsRepository(db)
    if category is None or user_id is None:
        raise HTTPException(status_code=503, detail={"These fields cannot be empty"}) 

    result= await db_expense.filter_rows_by_category(user_id,category)

    return result


@analytics_router.post("/filter_by_date/{date}", description= "Pass the target date in the URL using the **YYYY-MM-DD** format (e.g., `2026-12-16`).")
@limiter.limit(settings.default_limit)
async def filter_by_date(request: Request, user_id: uuid.UUID, date: DateType, db: AsyncSession = Depends(get_db)):
    
    db_expense= AnalyticsRepository(db)
    if date is None or user_id is None:
        raise HTTPException(status_code=503, detail={"These fields cannot be empty"}) 

    result= await db_expense.filter_rows_by_date(user_id,date)

    return result