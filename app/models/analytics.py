


from decimal import Decimal
from typing import Optional
import uuid

from pydantic import BaseModel
from datetime import date as DateType
from app.models.expense import Currency, ExpenseCategory


class FilterResponse(BaseModel):
    user_id: uuid.UUID
    id: uuid.UUID
    category: ExpenseCategory
    amount: Decimal
    currency: Currency
    vendors: Optional[str]
    description: Optional[str]
    date: DateType
    needs_review: bool

class Total_Amount_By_Category(BaseModel):
    user_id: uuid.UUID
    category: ExpenseCategory
    total_spent: dict
    needs_review: dict

class Total_Amount_By_Date(BaseModel):
    user_id: uuid.UUID
    start_date: Optional[DateType]
    end_date: Optional[DateType]
    total_spent: dict
    needs_review: dict