from fastapi import FastAPI, APIRouter, HTTPException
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

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class ContactInquiry(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    phone: str
    service: str
    message: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "new"

class ContactInquiryCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    service: str
    message: str

class ContactInquiryResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    service: str
    message: str
    timestamp: str
    status: str

# Services data
SERVICES = [
    {
        "id": "shoe-cleaning",
        "title": "Shoe Cleaning",
        "description": "Professional deep cleaning for all types of shoes. We restore leather, suede, and fabric shoes to their original glory.",
        "price_from": 499,
        "image": "https://images.pexels.com/photos/34510831/pexels-photo-34510831.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940",
        "features": ["Deep cleaning", "Stain removal", "Odor treatment", "Conditioning"]
    },
    {
        "id": "shoe-repair",
        "title": "Shoe Repair",
        "description": "Expert repair services including sole replacement, heel repair, and leather restoration for your precious footwear.",
        "price_from": 799,
        "image": "https://images.pexels.com/photos/34510831/pexels-photo-34510831.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940",
        "features": ["Sole replacement", "Heel repair", "Stitching repair", "Color restoration"]
    },
    {
        "id": "sneaker-restoration",
        "title": "Sneaker Restoration",
        "description": "Specialized restoration for premium sneakers. From deep cleaning to sole restoration and color touch-ups.",
        "price_from": 699,
        "image": "https://images.pexels.com/photos/6965875/pexels-photo-6965875.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940",
        "features": ["Deep cleaning", "Sole whitening", "Color restoration", "Protection coating"]
    },
    {
        "id": "handbag-cleaning",
        "title": "Handbag Cleaning & Repair",
        "description": "Premium care for luxury handbags. We handle Chanel, Louis Vuitton, Gucci, and all designer brands with expert precision.",
        "price_from": 999,
        "image": "https://images.unsplash.com/photo-1598099947145-e85cf7ca28?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NTYxODl8MHwxfHNlYXJjaHwxfHxsdXh1cnklMjBsZWF0aGVyJTIwaGFuZGJhZ3xlbnwwfHx8fDE3NzQ2NTYwNDV8MA&ixlib=rb-4.1.0&q=85",
        "features": ["Leather conditioning", "Hardware polishing", "Stain removal", "Color restoration"]
    }
]

# Testimonials data
TESTIMONIALS = [
    {
        "id": "1",
        "name": "Priya Sharma",
        "role": "Fashion Designer",
        "content": "Drycleanspace transformed my vintage Chanel bag. It looks brand new! Their attention to detail is remarkable.",
        "rating": 5
    },
    {
        "id": "2",
        "name": "Rahul Mehta",
        "role": "Business Executive",
        "content": "My limited edition Jordans were in terrible condition. The team restored them perfectly. Highly recommended!",
        "rating": 5
    },
    {
        "id": "3",
        "name": "Ananya Verma",
        "role": "Luxury Collector",
        "content": "Professional service with premium results. They understand the value of luxury items and treat them accordingly.",
        "rating": 5
    }
]

# Gallery images (before/after)
GALLERY = [
    {
        "id": "1",
        "before": "https://images.unsplash.com/photo-1695459590088-d6fd3cc97cfa?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzZ8MHwxfHNlYXJjaHwxfHxwcmVtaXVtJTIwc25lYWtlcnN8ZW58MHx8fHwxNzc0NjU2MDQ2fDA&ixlib=rb-4.1.0&q=85",
        "after": "https://images.unsplash.com/photo-1695459590088-d6fd3cc97cfa?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzZ8MHwxfHNlYXJjaHwxfHxwcmVtaXVtJTIwc25lYWtlcnN8ZW58MHx8fHwxNzc0NjU2MDQ2fDA&ixlib=rb-4.1.0&q=85",
        "category": "sneakers",
        "title": "Premium Sneaker Restoration"
    },
    {
        "id": "2",
        "before": "https://images.unsplash.com/photo-1611688599669-e0d5a0497670?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NTYxODl8MHwxfHNlYXJjaHw0fHxsdXh1cnklMjBsZWF0aGVyJTIwaGFuZGJhZ3xlbnwwfHx8fDE3NzQ2NTYwNDV8MA&ixlib=rb-4.1.0&q=85",
        "after": "https://images.unsplash.com/photo-1611688599669-e0d5a0497670?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NTYxODl8MHwxfHNlYXJjaHw0fHxsdXh1cnklMjBsZWF0aGVyJTIwaGFuZGJhZ3xlbnwwfHx8fDE3NzQ2NTYwNDV8MA&ixlib=rb-4.1.0&q=85",
        "category": "handbag",
        "title": "Designer Handbag Cleaning"
    },
    {
        "id": "3",
        "before": "https://images.unsplash.com/photo-1598099947145-e85cf7ca28?crop=entropy&cs=srgb&fm=jpg",
        "after": "https://images.unsplash.com/photo-1598099947145-e85cf7ca28?crop=entropy&cs=srgb&fm=jpg",
        "category": "handbag",
        "title": "Leather Bag Restoration"
    },
    {
        "id": "4",
        "before": "https://images.pexels.com/photos/6965875/pexels-photo-6965875.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940",
        "after": "https://images.pexels.com/photos/6965875/pexels-photo-6965875.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940",
        "category": "sneakers",
        "title": "Yeezy Cleaning & Care"
    }
]

# Business info
BUSINESS_INFO = {
    "whatsapp": "+919876543210",
    "email": "hello@drycleanspace.com",
    "phone": "+91 98765 43210",
    "address": "123 Premium Plaza, Fashion Street, Mumbai 400001",
    "instagram": "https://instagram.com/drycleanspace",
    "facebook": "https://facebook.com/drycleanspace"
}

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Drycleanspace API"}

@api_router.get("/services")
async def get_services():
    return SERVICES

@api_router.get("/services/{service_id}")
async def get_service(service_id: str):
    for service in SERVICES:
        if service["id"] == service_id:
            return service
    raise HTTPException(status_code=404, detail="Service not found")

@api_router.get("/testimonials")
async def get_testimonials():
    return TESTIMONIALS

@api_router.get("/gallery")
async def get_gallery():
    return GALLERY

@api_router.get("/business-info")
async def get_business_info():
    return BUSINESS_INFO

@api_router.post("/contact", response_model=ContactInquiryResponse)
async def create_contact_inquiry(input: ContactInquiryCreate):
    inquiry = ContactInquiry(**input.model_dump())
    
    # Convert to dict for MongoDB
    doc = inquiry.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    await db.contact_inquiries.insert_one(doc)
    
    return ContactInquiryResponse(
        id=inquiry.id,
        name=inquiry.name,
        email=inquiry.email,
        phone=inquiry.phone,
        service=inquiry.service,
        message=inquiry.message,
        timestamp=doc['timestamp'],
        status=inquiry.status
    )

@api_router.get("/contact", response_model=List[ContactInquiryResponse])
async def get_contact_inquiries():
    inquiries = await db.contact_inquiries.find({}, {"_id": 0}).to_list(1000)
    return inquiries

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
