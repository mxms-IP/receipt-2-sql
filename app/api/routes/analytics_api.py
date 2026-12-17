



import logging
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from app.core.config import get_settings
from app.core.limiter import limiter
from app.dependencies import get_db
from app.models.analytics import SummaryInput, SummaryOutput
from app.models.expense import ExpenseCategory
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date as DateType
from app.repositories.AnalyticsRepo import AnalyticsRepository
from app.services.llm.gemini import GeminiClient


settings= get_settings()
logger = logging.getLogger(__name__)
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


client= GeminiClient()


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


@analytics_router.get(
    "/summarize",
)
@limiter.limit(settings.extract_limit)
async def summarize(request: Request, user_id: uuid.UUID,start_date: Optional[DateType] = Query(default=None),
    end_date: Optional[DateType] = Query(default=None), db: AsyncSession = Depends(get_db)):
    
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )

    db_expense= AnalyticsRepository(db)
    total_spent_obj= await db_expense.total_spent_by_date(user_id,start_date,end_date)
    top_category= await db_expense.top_category(user_id,start_date,end_date)
    needs_review_count= await db_expense.filter_review_needed_by_range(user_id,start_date,end_date)
    transactions_all= await db_expense.filter_by_range(user_id,start_date,end_date)

    if len(transactions_all) == 0 or not total_spent_obj.total_spent:
        return SummaryOutput(
            period=f"{start_date} to {end_date}",
            summary_text=f"No transactions were logged from {start_date} to {end_date}.",
            total_spent={},
            top_category={},
            needs_review_count=0,
            flagged=False,
        )

    llm_input= SummaryInput(user_id= user_id, start_date= start_date, end_date= end_date, total_spent= total_spent_obj.total_spent, top_category=top_category,needs_review_count= needs_review_count, transaction_count= len(transactions_all))

    try:
        llm_response = await client.generate_summary(llm_input)
        if llm_response.flagged == True:
            return f"This spending summary for {llm_response.period} has been flagged for review, so an automated narrative wasn't generated. You can still check your recorded totals below, and {llm_response.needs_review_count} transactions currently need review."
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))
    
    return llm_response
