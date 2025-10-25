from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime

from app.models.database import get_db, Celebrity

router = APIRouter()

class CelebrityCreate(BaseModel):
    name: str
    username: str
    platform: str
    profile_url: str = None
    bio: str = None

class CelebrityResponse(BaseModel):
    id: int
    name: str
    username: str
    platform: str
    profile_url: str | None
    bio: str | None
    followers_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/", response_model=CelebrityResponse)
async def create_celebrity(celebrity: CelebrityCreate, db: Session = Depends(get_db)):
    """Add a new celebrity to track"""
    
    # Check if celebrity already exists
    existing = db.query(Celebrity).filter(
        Celebrity.username == celebrity.username,
        Celebrity.platform == celebrity.platform
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Celebrity already exists")
    
    db_celebrity = Celebrity(**celebrity.dict())
    db.add(db_celebrity)
    db.commit()
    db.refresh(db_celebrity)
    
    return db_celebrity

@router.get("/", response_model=List[CelebrityResponse])
async def list_celebrities(
    skip: int = 0,
    limit: int = 100,
    platform: str = None,
    db: Session = Depends(get_db)
):
    """List all tracked celebrities"""
    query = db.query(Celebrity)
    
    if platform:
        query = query.filter(Celebrity.platform == platform)
    
    celebrities = query.offset(skip).limit(limit).all()
    return celebrities

@router.get("/{celebrity_id}", response_model=CelebrityResponse)
async def get_celebrity(celebrity_id: int, db: Session = Depends(get_db)):
    """Get a specific celebrity"""
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    return celebrity

@router.delete("/{celebrity_id}")
async def delete_celebrity(celebrity_id: int, db: Session = Depends(get_db)):
    """Remove a celebrity from tracking"""
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    db.delete(celebrity)
    db.commit()
    
    return {"message": "Celebrity deleted successfully"}
