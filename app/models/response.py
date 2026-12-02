
from decimal import Decimal
from typing import Optional
import uuid
from pydantic import BaseModel
from datetime import date, datetime
from app.models.expense import Currency, ExpenseCategory


class ExpenseResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    request_id: uuid.UUID
    amount: Decimal
    currency: Currency
    category: ExpenseCategory
    vendor: Optional[str]
    description: Optional[str]
    date: date
    confidence:  float            
    raw_input:   str
    needs_review: bool
    created_at: datetime
    updated_at: Optional[datetime]
    

    class Config:
        from_attributes = True

class FailedItem(BaseModel):
    index: int
    reason: str
    
class BatchResponse(BaseModel):
    saved: list[ExpenseResponse]
    failed: list[FailedItem]