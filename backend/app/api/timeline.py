from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from pydantic import BaseModel
from datetime import datetime, timedelta

from app.models.database import get_db, Post, Event, Celebrity

router = APIRouter()

class TimelineItem(BaseModel):
    date: datetime
    type: str  # "post" or "event"
    celebrity_id: int | None
    celebrity_name: str | None
    content: str | None
    title: str | None
    engagement: dict | None
    
class TimelineResponse(BaseModel):
    celebrity_id: int
    celebrity_name: str
    start_date: datetime
    end_date: datetime
    items: List[TimelineItem]

@router.get("/{celebrity_id}", response_model=TimelineResponse)
async def get_timeline(
    celebrity_id: int,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    include_events: bool = True,
    db: Session = Depends(get_db)
):
    """Get timeline of posts and events for a celebrity"""
    
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    # Default to last 30 days if no dates provided
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    # Get posts
    posts = db.query(Post).filter(
        and_(
            Post.celebrity_id == celebrity_id,
            Post.posted_at >= start_date,
            Post.posted_at <= end_date
        )
    ).order_by(Post.posted_at).all()
    
    timeline_items = []
    
    # Add posts to timeline
    for post in posts:
        timeline_items.append(TimelineItem(
            date=post.posted_at,
            type="post",
            celebrity_id=celebrity_id,
            celebrity_name=celebrity.name,
            content=post.content,
            title=None,
            engagement={
                "likes": post.likes_count,
                "retweets": post.retweets_count,
                "replies": post.replies_count
            }
        ))
    
    # Add events if requested
    if include_events:
        events = db.query(Event).filter(
            and_(
                Event.event_date >= start_date,
                Event.event_date <= end_date
            )
        ).all()
        
        for event in events:
            timeline_items.append(TimelineItem(
                date=event.event_date,
                type="event",
                celebrity_id=None,
                celebrity_name=None,
                content=event.description,
                title=event.title,
                engagement=None
            ))
    
    # Sort by date
    timeline_items.sort(key=lambda x: x.date)
    
    return TimelineResponse(
        celebrity_id=celebrity_id,
        celebrity_name=celebrity.name,
        start_date=start_date,
        end_date=end_date,
        items=timeline_items
    )

@router.get("/{celebrity_id}/correlations")
async def get_post_event_correlations(
    celebrity_id: int,
    days_window: int = 7,
    db: Session = Depends(get_db)
):
    """Find correlations between posts and events"""
    
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    posts = db.query(Post).filter(Post.celebrity_id == celebrity_id).all()
    events = db.query(Event).all()
    
    correlations = []
    
    for post in posts:
        # Find events within the time window
        nearby_events = [
            e for e in events
            if abs((e.event_date - post.posted_at).days) <= days_window
        ]
        
        if nearby_events:
            correlations.append({
                "post_id": post.id,
                "post_date": post.posted_at,
                "post_content": post.content[:100] if post.content else "",
                "related_events": [
                    {
                        "event_id": e.id,
                        "event_title": e.title,
                        "event_date": e.event_date,
                        "days_difference": (e.event_date - post.posted_at).days
                    }
                    for e in nearby_events
                ]
            })
    
    return {
        "celebrity_id": celebrity_id,
        "celebrity_name": celebrity.name,
        "days_window": days_window,
        "correlations": correlations,
        "total_correlations": len(correlations)
    }
