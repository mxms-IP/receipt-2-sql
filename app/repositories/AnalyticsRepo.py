

from collections import defaultdict
from decimal import Decimal
import logging
from typing import List
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, null, select

from app.core.database import ExpenseDB
from app.models.analytics import By_Category
from app.models.expense import ExpenseCategory
from app.models.response import ExpenseResponse


logger = logging.getLogger(__name__)


class AnalyticsRepository:

    def __init__(self, db: AsyncSession):
            self.db = db

    def get_total_spent(self, rows) -> dict:

        total_dict: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0"))
        for row in rows:
             curr= row.currency
             total_dict[curr] += Decimal(str(row.amount or 0))
        return total_dict

    def get_vendors_list(self, rows: List) -> List:
        vendors_dict: defaultdict[str, int] = defaultdict(int)
    
        for row in rows:
            if row.vendor is not None:
                vendor = row.vendor.strip().lower()
                if vendor:
                    vendors_dict[vendor] += 1
        return list(vendors_dict)
    
    def get_currency(self, expenses: List) -> List:
            currency =[]
            for items in expenses:
                currency.append(items.currency)
            return currency

    def clean_vendor(raw_vendor: str | None) -> str | None:
        if not raw_vendor:
            return None
        cleaned = " ".join(raw_vendor.strip().split())
        return cleaned.title() if cleaned else None
    
    async def filter_rows_by_category(self, user_id: uuid.UUID, category: ExpenseCategory)-> By_Category:

        if category is None or not ExpenseResponse.check_user_exists(user_id):
            raise ValueError("Invalid user_id or category")
             
        stmt= select(ExpenseDB.user_id, ExpenseDB.category, ExpenseDB.amount, ExpenseDB.vendor, ExpenseDB.currency).where(ExpenseDB.user_id == user_id, ExpenseDB.category == category)
        response= await self.db.execute(stmt)

        result= response.all()
        total_spent = self.get_total_spent(result)
        vendors= self.get_vendors_list(result)
        currency= list(total_spent.keys())

        filtered_result= By_Category(user_id= user_id, category=category, total_spent=total_spent, currency= currency, vendors=vendors)

        return filtered_result

    
             
             
