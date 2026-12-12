import binascii
from decimal import Decimal
from typing import Any, Optional
from datetime import date as DateType
import uuid
from pydantic import BaseModel, Field, ValidationError, field_validator
import base64

from app.models.expense import Currency, ExpenseCategory


class ExtractRequest(BaseModel):
    raw_text: str
    
class ImageExtractRequest(BaseModel):
    image_data: str
    mime_type: str

    @field_validator("image_data")
    @classmethod
    def validate_base64(cls, v: str) -> str:
        try:
            base64.b64decode(v, validate=True)  
            
        except binascii.Error as e:
            raise ValueError("Error, please upload an image again")
    
        return v


class ApproveRequest(BaseModel):
    amount: Optional[Decimal] = Field(default=None, gt=0, lt=Decimal("10000000"))
    currency: Optional[Currency] = None
    category: Optional[ExpenseCategory] = None
    vendor: Optional[str] = None
    description: Optional[str] = None
    date: Optional[DateType] = None
    needs_review: Optional[bool] = None

    @field_validator("amount")
    @classmethod
    def reject_null(cls, v: Optional[Decimal]) -> Decimal:
        if v is None:
            raise ValueError("amount cannot be null")
        return v

    @field_validator("date")
    @classmethod
    def date_cannot_be_future(cls, v: DateType) -> DateType:
        if v is None:
            raise ValueError(f"Date cannot be empty")
        
        if v > DateType.today():
                raise ValueError(
                    f"Expense date {v} is in the future. "
                    f"Today is {DateType.today()}."
                )
        return v

    class Config:
        from_attributes = True

class UpdateRequest(BaseModel):
    amount:   Decimal          = Field(gt=0, lt=Decimal("10000000")) 
    currency: Currency
    category: ExpenseCategory
    vendor: Optional[str] = None
    needs_review: bool
    description: Optional[str] = None
    date: DateType

    @field_validator("date")
    @classmethod
    def date_cannot_be_future(cls, v: DateType) -> DateType:
        if v is None:
            raise ValueError(f"Date cannot be empty")
                
        if v > DateType.today():
                raise ValueError(
                    f"Expense date {v} is in the future. "
                    f"Today is {DateType.today()}."
                )
        return v

    @field_validator("amount", mode="before")
    @classmethod
    def clean_amount(cls, v: Any) -> Any:
        if v is None or v == "":
            raise ValueError("Amount cannot be empty.")
        if isinstance(v, str):
            return v.replace("$", "").replace(",", "").strip()
        return v
    

    class Config:
        from_attributes = True