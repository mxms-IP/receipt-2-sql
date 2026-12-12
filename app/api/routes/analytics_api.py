



import logging

from fastapi import APIRouter, Depends, Request
from app.core.config import get_settings
from app.core.limiter import limiter
from app.dependencies import get_db

settings= get_settings()
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/filter_by_category/{category}")
@limiter.limit(settings.default_limit)
async def filter_by_category(request: Request, ExpenseCategory category, db: AsyncSession = Depends(get_db)):


