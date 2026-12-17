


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

class SummaryInput(BaseModel):
    user_id: uuid.UUID
    start_date: Optional[DateType]
    end_date: Optional[DateType]
    total_spent: dict[str, Decimal]        
    top_category: dict          
    needs_review_count: int
    transaction_count: int

class SummaryOutput(BaseModel):
    period: str                    # "2026-11-01 to 2026-11-30"
    summary_text: str              # the narrated sentence(s)
    total_spent: dict[str, Decimal]   # echoed back from input — the LLM didn't invent this
    top_category: dict[str, tuple]     # same — echoed, not generated
    needs_review_count: int           # same
    flagged: bool                     # true if guardrail check failed