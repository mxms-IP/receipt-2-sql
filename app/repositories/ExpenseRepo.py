import logging
import uuid
from pydantic import ValidationError
from sqlalchemy import select, text, update
from sqlalchemy.exc import SQLAlchemyError
from app.core.database import AsyncSessionLocal, ExpenseDB
from app.models.expense import Expense
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.response import ExpenseResponse
from app.models.requests import ApproveRequest, UpdateRequest

logger = logging.getLogger(__name__)

class ExpenseRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _to_rows(self, expense: Expense, user_id, request_id) -> ExpenseDB:
        db_expense = ExpenseDB(
            user_id= user_id,
            request_id=request_id,
            amount=expense.amount,
            currency=expense.currency,
            category=expense.category,
            vendor = expense.vendor,
            date = expense.date,
            description = expense.description,
            confidence= expense.confidence,
            raw_input= expense.raw_input,
            needs_review= expense.needs_review
          
        )
        return db_expense

    async def save_many(self, expenses: list[Expense], user_id: uuid.UUID, request_id: uuid.UUID) -> list[ExpenseResponse]:
        if not expenses:
            return []   
                         
        rows = []
        
        for item in expenses:
            orm_object= self._to_rows(item, user_id, request_id)
            rows.append(orm_object) 

        try:
            self.db.add_all(rows)
            await self.db.commit()
            for row in rows:
                await self.db.refresh(row)

        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error(f"Database error: {e}")
            raise SQLAlchemyError("Data could not be saved in the database. Try again")
            
           
        return [ExpenseResponse.model_validate(r) for r in rows]

    async def get_needs_review(self, user_id: uuid.UUID) -> list:
        expenses= []
        stmt = select(ExpenseDB).where(ExpenseDB.needs_review == True,ExpenseDB.user_id == user_id)
        response= await self.db.execute(stmt)
    
        
        for row in response.scalars().all():
            result= ExpenseResponse.model_validate(row)
            expenses.append(result)
        return expenses

    async def get_all(self, user_id: uuid.UUID)-> list:
        expenses= []
        stmt= select(ExpenseDB).where(ExpenseDB.user_id == user_id)
        response= await self.db.execute(stmt)

        for row in response.scalars().all():
            result= ExpenseResponse.model_validate(row)
            expenses.append(result)
        return expenses

    async def update(self, id: uuid.UUID, user_id: uuid.UUID, expense: UpdateRequest) -> ExpenseResponse:
        stmt = (
                    update(ExpenseDB)
                    .where(ExpenseDB.id == id, ExpenseDB.user_id == user_id)
                    .values(
                        amount=expense.amount,
                        currency=expense.currency,
                        category=expense.category,
                        vendor=expense.vendor.lower(),
                        date=expense.date,
                        description=expense.description,
                        needs_review=False
                    )
                    .returning(ExpenseDB)
                )
      
        response = await self.db.execute(stmt)

        await self.db.commit()

        row = response.scalars().first()
        expense_response = ExpenseResponse.model_validate(row) if row else None
        
        return expense_response

    async def approve(self, id: uuid.UUID, user_id: uuid.UUID, expense: ApproveRequest) -> ExpenseResponse:
            stmt = (
                        update(ExpenseDB)
                        .where(ExpenseDB.id == id, ExpenseDB.user_id == user_id)
                        .values(**expense)
                        .returning(ExpenseDB)
                    )
          
            response = await self.db.execute(stmt)
    
            await self.db.commit()
    
            row = response.scalars().first()
            expense_response = ExpenseResponse.model_validate(row) if row else None
            
            return expense_response
    

    async def get_expense_by_id(self,user_id: uuid.UUID, id: uuid.UUID)-> ExpenseResponse:

        stmt = select(ExpenseDB).where(ExpenseDB.id == id, ExpenseDB.user_id == user_id)
        response= await self.db.execute(stmt)
        row = response.scalars().first()  # Extracts the row as a dict-like object (or None)

        if row is None:
            return None

        expense_response = ExpenseResponse.model_validate(row)
        return expense_response

    async def check_user_exists(self,user_id: uuid.UUID):

        stmt = select(ExpenseDB).where(ExpenseDB.user_id == user_id)
        response= await self.db.execute(stmt)
        row = response.scalars().first() 
        if row is None:
            return False

        return True


    # first in update 