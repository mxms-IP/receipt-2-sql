

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db
from app.models.expense import Expense
from app.repositories.ExpenseRepo import ExpenseRepository
from app.models.requests import ApproveRequest, UpdateRequest


review_router= APIRouter(tags=["review"])

@review_router.get("/expenses/review-queue/{user_id}")
async def needs_reviews(user_id: uuid.UUID, db: AsyncSession = Depends(get_db)):

    db_expense= ExpenseRepository(db)
    response= await db_expense.get_needs_review(user_id)

    return response


# @review_router.put("/expenses/{id}/update/{user_id}")
# async def update(user_id: uuid.UUID, id: uuid.UUID , request: UpdateRequest, db: AsyncSession = Depends(get_db)):

#     db_expense= ExpenseRepository(db)
#     updated_response= await db_expense.update(id,user_id, request)

#     if updated_response is None:
#         raise HTTPException(status_code=404, detail="This id does not exist for this user")

#     return {"status": "approved", "response": updated_response}


@review_router.patch("/expenses/{id}/approve/{user_id}")
async def approve(user_id: uuid.UUID, id: uuid.UUID, request: ApproveRequest, db: AsyncSession = Depends(get_db)):

    db_expense= ExpenseRepository(db)
    response= await db_expense.get_expense_by_id(user_id,id)

    if response is None:
        raise HTTPException(status_code=404, detail="This id does not exist for this user")
    else:
        approve_data= request.model_dump(exclude_unset=True)
        approve_data.setdefault("needs_review", False)
        approved_response= await db_expense.approve(id, user_id, approve_data)

    return {"status": "approved", "response": approved_response}