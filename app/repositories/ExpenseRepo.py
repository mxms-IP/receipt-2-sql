import logging
import uuid
from pydantic import ValidationError
from sqlalchemy import select, text, update
from sqlalchemy.exc import SQLAlchemyError
from app.core.database import AsyncSessionLocal, ExpenseDB
from app.models.expense import Expense
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.requests import ApproveRequest
from app.models.response import ExpenseResponse

logger = logging.getLogger(__name__)

class ExpenseRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def save(self, expense: Expense) -> ExpenseDB:
        db_expense = ExpenseDB(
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

        #self.db.add(db_expense)
        #expense_response = ExpenseResponse.model_validate(db_expense)

        return db_expense

    async def save_many(self, expenses: list[Expense]) -> list[ExpenseResponse]:
        if not expenses:
            return []   
                         
        rows = []
        
        for item in expenses:
            orm_object= self.save(item)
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

    async def get_needs_review(self) -> list:
        expenses= []
        stmt = select(ExpenseDB).where(ExpenseDB.needs_review == True)
        response= await self.db.execute(stmt)
    
        
        for row in response.scalars().all():
            result= ExpenseResponse.model_validate(row)
            expenses.append(result)
        return expenses

    async def get_all(self)-> list:
        expenses= []
        stmt= select(ExpenseDB)
        response= await self.db.execute(stmt)

        for row in response.scalars().all():
            result= ExpenseResponse.model_validate(row)
            expenses.append(result)
        return expenses

    async def update(self,id: uuid.UUID, expense: ApproveRequest) -> ExpenseResponse:
        stmt = (
                    update(ExpenseDB)
                    .where(ExpenseDB.id == id)
                    .values(
                        amount=expense.amount,
                        currency=expense.currency,
                        category=expense.category,
                        vendor=expense.vendor,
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

    async def get_expenseby_id(self, expense_id: uuid.UUID):

        stmt = select(ExpenseDB).where(ExpenseDB.id == expense_id)
        response= await self.db.execute(stmt)
        row = response.scalars().first()  # Extracts the row as a dict-like object (or None)

        if row is None:
            return None

        expense_response = ExpenseResponse.model_validate(row)

        return expense_response