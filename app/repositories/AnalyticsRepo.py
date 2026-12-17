

from collections import defaultdict
from decimal import Decimal
from operator import itemgetter
from fastapi import HTTPException
import logging
from typing import List
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, null, select
from datetime import date as DateType
from app.core.database import ExpenseDB
from app.models.analytics import FilterResponse, Total_Amount_By_Category, Total_Amount_By_Date
from app.models.expense import ExpenseCategory
from app.models.response import ExpenseResponse


logger = logging.getLogger(__name__)


class AnalyticsRepository:

    def __init__(self, db: AsyncSession):
            self.db = db

    async def check_user_exists(self,user_id: uuid.UUID):
    
            stmt = select(ExpenseDB).where(ExpenseDB.user_id == user_id)
            response= await self.db.execute(stmt)
            row = response.scalars().first() 
            if row is None:
                return False
    
            return True
    
    def get_total_spent(self, rows) -> dict:

        total_dict: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0"))
        for row in rows:
             curr= row.currency
             total_dict[curr] += Decimal(str(row.amount or 0))
        return total_dict

    def get_total_review_status(self, rows) -> dict:
        total_dict: defaultdict[str, int] = defaultdict(int)
        for row in rows:
            total_dict[row.needs_review] += 1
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

    def get_categories(self, expenses: List) -> dict:
        categories: defaultdict[tuple, Decimal] = defaultdict(lambda: Decimal("0"))

        for row in expenses:
           categories[(row.category, row.currency)] += Decimal(str(row.amount or 0))
        return categories

    def get_top_category(self, categories: dict) -> dict:

        by_currency: defaultdict[str, dict] = defaultdict(dict)
        for (category, currency), amount in categories.items():
            by_currency[currency][category] = amount
            
  
        top_category_per_currency: defaultdict[str, dict] = defaultdict(dict)
        for currency, amount_per_category in by_currency.items():
            top_category_per_currency[currency]= max(amount_per_category.items(), key=itemgetter(1), default= None)

        return top_category_per_currency
    
    def clean_vendor(self, raw_vendor: str | None) -> str | None:
        if not raw_vendor:
            return None
        cleaned = " ".join(raw_vendor.strip().split())
        return cleaned.title() if cleaned else None
    

    async def filter_rows_by_category(self, user_id: uuid.UUID, category: ExpenseCategory)-> List:

            if category is None or not await self.check_user_exists(user_id):
                raise HTTPException(status_code=422, detail="Invalid user_id or category")

            results= []
                 
            stmt= select(ExpenseDB.id, ExpenseDB.user_id, ExpenseDB.category, ExpenseDB.amount, ExpenseDB.vendor, ExpenseDB.currency, ExpenseDB.description, ExpenseDB.date, ExpenseDB.needs_review).where(ExpenseDB.user_id == user_id, ExpenseDB.category == category)
            response= await self.db.execute(stmt)
    
            filtered_result= response.all()

            for row in filtered_result:
                expense= FilterResponse(user_id= row.user_id, id= row.id, category= row.category, amount= row.amount, currency= row.currency, vendors=row.vendor, description=row.description, date= row.date, needs_review= row.needs_review)
                results.append(expense)
                
            return results

    async def top_category(self, user_id: uuid.UUID, start_date: DateType, end_date: DateType):
    
                if not await self.check_user_exists(user_id):
                    raise HTTPException(status_code=422, detail="User does not exist")
    
                results= []
                     
                stmt= select(ExpenseDB.id, ExpenseDB.user_id, ExpenseDB.category, ExpenseDB.amount, ExpenseDB.vendor, ExpenseDB.currency, ExpenseDB.description, ExpenseDB.date, ExpenseDB.needs_review).where(ExpenseDB.user_id == user_id)
                if start_date is not None:
                    stmt = stmt.where(ExpenseDB.date >= start_date)

                if end_date is not None:
                    stmt = stmt.where(ExpenseDB.date <= end_date)

                response= await self.db.execute(stmt)
                filtered_result= response.all()

                category= self.get_categories(filtered_result)
                top_category= self.get_top_category(category)
                    
                return top_category
    

    async def filter_rows_by_date(self, user_id: uuid.UUID, date: DateType) -> List:
    
            if date is None or not await self.check_user_exists(user_id):
                        raise HTTPException(status_code=422, detail="Invalid user_id or date")
            
        
            results= []
            stmt= select(ExpenseDB.id, ExpenseDB.user_id, ExpenseDB.category, ExpenseDB.amount, ExpenseDB.vendor, ExpenseDB.currency, ExpenseDB.description, ExpenseDB.date, ExpenseDB.needs_review).where(ExpenseDB.user_id == user_id, ExpenseDB.date == date)
            response= await self.db.execute(stmt)
            
            filtered_result= response.all()
        
            for row in filtered_result:
                expense= FilterResponse(user_id= row.user_id, id= row.id, category= row.category, amount= row.amount, currency= row.currency, vendors=row.vendor, description=row.description, date= row.date, needs_review= row.needs_review)
                results.append(expense)
                        
            return results

    async def total_spent_by_category(self, user_id: uuid.UUID, category: ExpenseCategory)-> Total_Amount_By_Category:
    
            if category is None or not await self.check_user_exists(user_id):
                raise HTTPException(status_code=422, detail="Invalid user_id or category")
                 
            stmt= select(ExpenseDB.user_id, ExpenseDB.category, ExpenseDB.amount, ExpenseDB.currency, ExpenseDB.needs_review).where(ExpenseDB.user_id == user_id, ExpenseDB.category == category)
            response= await self.db.execute(stmt)
    
            result= response.all()
            total_spent = self.get_total_spent(result)
            total_reviews= self.get_total_review_status(result)
          
    
            filtered_result= Total_Amount_By_Category(user_id= user_id, category=category, total_spent=total_spent, needs_review=total_reviews)
    
            return filtered_result

    async def total_spent_by_date(self, user_id: uuid.UUID, start_date: DateType, end_date: DateType)-> Total_Amount_By_Date:
        
                if start_date is None and end_date is None or not await self.check_user_exists(user_id):
                    raise HTTPException(status_code=422, detail="Invalid user_id or date range")
                     
                stmt= select(ExpenseDB.user_id, ExpenseDB.category, ExpenseDB.amount, ExpenseDB.currency, ExpenseDB.needs_review).where(ExpenseDB.user_id == user_id)
                if start_date is not None:
                    stmt = stmt.where(ExpenseDB.date >= start_date)

                if end_date is not None:
                    stmt = stmt.where(ExpenseDB.date <= end_date)
                response= await self.db.execute(stmt)
        
                result= response.all()
                total_spent = self.get_total_spent(result)
                total_reviews= self.get_total_review_status(result)
                          
        
                filtered_result= Total_Amount_By_Date(user_id= user_id, start_date=start_date, end_date= end_date, total_spent=total_spent, needs_review=total_reviews)
        
                return filtered_result


    async def filter_by_range(self, user_id: uuid.UUID, start_date: DateType, end_date: DateType)-> list:
        
                if start_date is None and end_date is None or not await self.check_user_exists(user_id):
                    raise HTTPException(status_code=422, detail="Invalid user_id or date range")
                     
                stmt= select(ExpenseDB.id, ExpenseDB.user_id, ExpenseDB.category, ExpenseDB.amount, ExpenseDB.vendor, ExpenseDB.currency, ExpenseDB.description, ExpenseDB.date, ExpenseDB.needs_review).where(ExpenseDB.user_id == user_id)
                            
                if start_date is not None:
                    stmt = stmt.where(ExpenseDB.date >= start_date)

                if end_date is not None:
                    stmt = stmt.where(ExpenseDB.date <= end_date)
                response= await self.db.execute(stmt)
                filtered_result= response.all()

                results=[]

                for row in filtered_result:
                    expense= FilterResponse(user_id= row.user_id, id= row.id, category= row.category, amount= row.amount, currency= row.currency, vendors=row.vendor, description=row.description, date= row.date, needs_review= row.needs_review)
                    results.append(expense)
                            
                return results

    async def filter_review_needed_by_range(self, user_id: uuid.UUID, start_date: DateType, end_date: DateType)-> int:
            
                    if start_date is None and end_date is None or not await self.check_user_exists(user_id):
                        raise HTTPException(status_code=422, detail="Invalid user_id or date range")
                         
                    stmt= select(func.count(ExpenseDB.id)).where(ExpenseDB.user_id == user_id, ExpenseDB.needs_review == True)
                                
                    if start_date is not None:
                        stmt = stmt.where(ExpenseDB.date >= start_date)
    
                    if end_date is not None:
                        stmt = stmt.where(ExpenseDB.date <= end_date)

                    response= await self.db.execute(stmt)
                    result= response.scalar_one()
                                
                    return result
    
             
             
