import binascii
from decimal import Decimal
from typing import Optional
from datetime import date, datetime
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
    amount: Optional[Decimal] = None
    currency: Optional[Currency] = None
    category: Optional[ExpenseCategory] = None
    vendor: Optional[str] = None
    description: Optional[str] = None
    date: Optional[date] = None
    needs_review: Optional[bool] = None

    class Config:
        from_attributes = True
