from fastapi import FastAPI, APIRouter, File, UploadFile, Form
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import asyncio
import random
import uvicorn 


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')


mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]



app = FastAPI()




MONGO_URL = "mongodb://localhost:27017" 
DB_NAME = "kyc_database"  


client = None
db = None

@app.on_event("startup")
async def startup_db_client():
    global client, db
    try:
        
        client = AsyncIOMotorClient(MONGO_URL)
        db = client[DB_NAME]
        
        
        await client.admin.command('ping')
        print("✅ Local MongoDB Connected Successfully!")
        
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        print("Check karein ki kya MongoDB Service background mein chal rahi hai?")

@app.on_event("shutdown")
async def shutdown_db_client():
    global client
    if client:
        client.close()
        print("🔻 MongoDB Connection Closed")

@app.get("/")
async def read_root():
    return {"message": "Server is running with Local MongoDB"}


if __name__ == "_main_":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)


app = FastAPI()


api_router = APIRouter(prefix="/api")



class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str


class KYCVerification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    status: str  
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class VerificationResponse(BaseModel):
    status: str
    message: str
    verification_id: str


@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks


async def mock_verify_kyc(has_id_card: bool, has_selfie: bool) -> str:
    """Mock verification: Approved if both images present, else Rejected"""
    await asyncio.sleep(2)  
    
    if has_id_card and has_selfie:
        return "Approved"
    else:
        return "Rejected"

@api_router.post("/verify", response_model=VerificationResponse)
async def verify_kyc(
    name: str = Form(...),
    email: str = Form(...),
    id_card: UploadFile = File(...),
    selfie: UploadFile = File(...)
):
    """KYC Verification endpoint - accepts name, email, and two image files"""
    
    
    import re
    email_pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    if not re.match(email_pattern, email):
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="Invalid email format")
    
    
    has_id_card = id_card is not None and id_card.filename
    has_selfie = selfie is not None and selfie.filename
    
    
    verification_status = await mock_verify_kyc(has_id_card, has_selfie)
    
    
    verification = KYCVerification(
        name=name,
        email=email,
        status=verification_status
    )
    
    
    doc = verification.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.kyc_verifications.insert_one(doc)
    
    
    if verification_status == "Approved":
        message = f"Congratulations {name}! Your KYC verification has been approved."
    else:
        message = f"Sorry {name}, your KYC verification was rejected. Please ensure both ID card and selfie are provided."
    
    return VerificationResponse(
        status=verification_status,
        message=message,
        verification_id=verification.id
    )

@api_router.get("/verifications", response_model=List[KYCVerification])
async def get_verifications():
    """Get all KYC verifications"""
    verifications = await db.kyc_verifications.find({}, {"_id": 0}).to_list(1000)
    
    
    for verification in verifications:
        if isinstance(verification['timestamp'], str):
            verification['timestamp'] = datetime.fromisoformat(verification['timestamp'])
    
    return verifications


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()