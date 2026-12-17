



import logging
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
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


@analytics_router.get("/filter_by_category/{category}")
@limiter.limit(settings.default_limit)
async def filter_by_category(request: Request, user_id: uuid.UUID, category: ExpenseCategory, db: AsyncSession = Depends(get_db)):
    
    db_expense= AnalyticsRepository(db)
    result= await db_expense.filter_rows_by_category(user_id,category)

    return result


@analytics_router.get("/filter_by_date/{date}", description= "Pass the target date in the URL using the **YYYY-MM-DD** format (e.g., `2026-12-16`).")
@limiter.limit(settings.default_limit)
async def filter_by_date(request: Request, user_id: uuid.UUID, date: DateType, db: AsyncSession = Depends(get_db)):
    
    db_expense= AnalyticsRepository(db)
    result= await db_expense.filter_rows_by_date(user_id,date)

    return result

@analytics_router.get(
    "/filter_by_date_range",
    description="Pass the target dates in the URL using the **YYYY-MM-DD** format (e.g., 2026-12-16).",
)
@limiter.limit(settings.default_limit)
async def total_spent_by_date_range(request: Request, user_id: uuid.UUID, start_date: Optional[DateType] = Query(default=None),
    end_date: Optional[DateType] = Query(default=None), db: AsyncSession = Depends(get_db)):
    
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )

    
    db_expense= AnalyticsRepository(db)
    result= await db_expense.filter_by_range(user_id, start_date, end_date)

    return result



@analytics_router.get("/total_spent_by_category/{category}")
@limiter.limit(settings.default_limit)
async def total_spent_by_category(request: Request, user_id: uuid.UUID, category: ExpenseCategory, db: AsyncSession = Depends(get_db)):
    
    db_expense= AnalyticsRepository(db)
    result= await db_expense.total_spent_by_category(user_id,category)

    return result

@analytics_router.get(
    "/total_spent_by_date_range",
    description="Pass the target dates in the URL using the **YYYY-MM-DD** format (e.g., 2026-12-16).",
)
@limiter.limit(settings.default_limit)
async def total_spent_by_date_range(request: Request, user_id: uuid.UUID, start_date: Optional[DateType] = Query(default=None),
    end_date: Optional[DateType] = Query(default=None), db: AsyncSession = Depends(get_db)):
    
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )

    
    db_expense= AnalyticsRepository(db)
    result= await db_expense.total_spent_by_date(user_id, start_date, end_date)

    return result


@analytics_router.get(
    "/top_category",
    description="Pass the target dates in the URL using the **YYYY-MM-DD** format (e.g., 2026-12-16).",
)
@limiter.limit(settings.default_limit)
async def top_category(request: Request, user_id: uuid.UUID,start_date: Optional[DateType] = Query(default=None),
    end_date: Optional[DateType] = Query(default=None), db: AsyncSession = Depends(get_db)):
    
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )

    db_expense= AnalyticsRepository(db)
    result= await db_expense.top_category(user_id,start_date, end_date)

    return result
