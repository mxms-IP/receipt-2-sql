# app/api/routes/expenses.py

import base64
import logging
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import ValidationError
from app.dependencies import get_db
from app.models.response import BatchResponse, ExpenseResponse, FailedItem
from app.models.requests import ExtractRequest, ImageExtractRequest
from app.models.expense import Expense
from app.repositories.ExpenseRepo import ExpenseRepository
from app.services.llm.gemini import GeminiClient
from app.services.llm.openrouter import OpenRouterClient
from app.services.audio.whisper import WhisperClient
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
import tempfile
import os

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/expenses", tags=["expenses"])

#client = OpenRouterClient()
client= GeminiClient()
whisper = WhisperClient()

user_id= "a83fa17a-8092-4054-9c9d-ff15648144e9"

ALLOWED_MIME_TYPES_IMAGES = {
    "image/jpeg", "image/jpg", "image/png", "image/webp",
}
ALLOWED_MIME_TYPES_AUDIO = {
    "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/ogg", "audio/mp4", "audio/x-m4a"
}

MAX_FILE_SIZE = 5 * 1024 * 1024

@router.get("/get-all-expense/{user_id}")
async def get_all_expenses(user_id: uuid.UUID, db: AsyncSession = Depends(get_db)):

     db_expense = ExpenseRepository(db)
     response = await db_expense.get_all(user_id)

     return response

#user id should be passed here to know which user is giving prompt and uuid value should be assigned to request_id after sending request to LLM
@router.post("/extract_from_text/{user_id}")
async def extract_expense(request: ExtractRequest, user_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> BatchResponse:
    # take the raw_text from the request object
    # and pass it to client.extract_expense()
 
    request_id= uuid.uuid4()
    raw_input= request.raw_text
    try:

        llm_response= await client.extract_expense(raw_input)
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))

    failed=[]
    saved=[]

    db_expense= ExpenseRepository(db)
    try:
        if llm_response["valid"]:
            
            saved= await db_expense.save_many(llm_response["valid"], user_id, request_id)
                
        if llm_response["failed"]:
            for item in llm_response["failed"]:
                failed_item= FailedItem(index=item["index"],reason=item["reason"])
                failed.append(failed_item)
                
    except ValidationError as e:
            # log the error
            # then raise a ValueError explaining pydantic validation failed
            logger.error(f"Pydantic validation failed: {e}")
            raise ValueError("Data failed to pass pydantic validation")
    

 
    batch_response= BatchResponse(saved=saved,failed=failed)

    return batch_response

@router.post("/extract_from_image/{user_id}")
async def extract_expense_from_image(user_id: uuid.UUID, file: UploadFile = File(...),  db: AsyncSession = Depends(get_db)) -> BatchResponse :

    content = await file.read()
    # Validation 1: check file.content_type is in ALLOWED_MIME_TYPES
    # if not, raise HTTPException with status_code=400
    if file.content_type not in ALLOWED_MIME_TYPES_IMAGES:
        raise HTTPException(status_code=400, detail="Unsupported format. Supported formats are jpeg,jpg,png,webp.")
    
    # Validation 2: read the file bytes into a variable called content
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 5MB.")
    
    request_id= uuid.uuid4()
    encoded_string = base64.b64encode(content).decode("utf-8")

    try:
        llm_response = await client.extract_expense_from_image(encoded_string, file.content_type)
    except ValueError as e:
            raise HTTPException(status_code=503, detail=str(e))


    failed=[]
    saved=[]
    db_expense= ExpenseRepository(db)

    if llm_response["valid"]:
        saved= await db_expense.save_many(llm_response["valid"], user_id, request_id)
           
    if llm_response["failed"]:
        for item in llm_response["failed"]:
            failed_item= FailedItem(index=item["index"],reason=item["reason"])
            failed.append(failed_item)

 
    batch_response= BatchResponse(saved=saved,failed=failed)

    return batch_response

@router.post("/extract_from_audio/{user_id}")
async def extract_expense_from_audio(user_id: uuid.UUID, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)) -> BatchResponse :

    if file.content_type not in ALLOWED_MIME_TYPES_AUDIO:
            raise HTTPException(status_code=400, detail="Unsupported format. Supported formats are mp3, wav, ogg, m4a.")
        

    contents= await file.read() #gets bytes
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name 

    request_id= uuid.uuid4()
    try:
        content_text= await whisper.transcribe(tmp_path)
        llm_response=  await client.extract_expense(content_text)

    except ValueError as e:
            raise HTTPException(status_code=503, detail=str(e))
    finally:
        os.remove(tmp_path)

    db_expense= ExpenseRepository(db)

    failed=[]
    saved=[]

    if llm_response["valid"]:
        saved= await db_expense.save_many(llm_response["valid"], user_id, request_id)
                
    if llm_response["failed"]:
            for item in llm_response["failed"]:
                failed_item= FailedItem(index=item["index"],reason=item["reason"])
                failed.append(failed_item)
    
     
    batch_response= BatchResponse(saved=saved,failed=failed)
              
    return batch_response

    

