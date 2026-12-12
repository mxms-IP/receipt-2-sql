


from decimal import Decimal
import uuid

from pydantic import BaseModel

from app.models.expense import Currency, ExpenseCategory


class By_Category(BaseModel):
    user_id: uuid.UUID
    category: ExpenseCategory
    total_spent: Decimal
    currency: Currency
    vendors: list[str]
    #date is optional here will be range in future
