import os
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.models.database import get_db, Post, Celebrity
from app.services.replicate_service import replicate_service

router = APIRouter()

class PostResponse(BaseModel):
    id: int
    celebrity_id: int
    post_id: str
    platform: str
    content: str | None
    posted_at: datetime
    likes_count: int
    retweets_count: int
    replies_count: int
    url: str | None
    sentiment_score: float | None
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.get("/{celebrity_id}", response_model=List[PostResponse])
async def get_celebrity_posts(
    celebrity_id: int,
    skip: int = 0,
    limit: int = 50,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get posts for a specific celebrity"""
    
    # Verify celebrity exists
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    query = db.query(Post).filter(Post.celebrity_id == celebrity_id)
    
    if start_date:
        query = query.filter(Post.posted_at >= start_date)
    if end_date:
        query = query.filter(Post.posted_at <= end_date)
    
    posts = query.order_by(Post.posted_at.desc()).offset(skip).limit(limit).all()
    return posts

@router.post("/{celebrity_id}/collect")
async def collect_posts(
    celebrity_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    print(">>> Collect called for celebrity ID:", celebrity_id)
    print(">>> TWITTER_API_KEY =", os.getenv("TWITTER_API_KEY"))

    """Trigger collection of posts for a celebrity"""
    
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    # Add background task to collect posts
    background_tasks.add_task(collect_celebrity_posts, celebrity_id)
    
    return {
        "message": "Post collection started",
        "celebrity_id": celebrity_id,
        "celebrity_name": celebrity.name
    }

@router.get("/{celebrity_id}/stats")
async def get_post_stats(celebrity_id: int, db: Session = Depends(get_db)):
    """Get statistics about a celebrity's posts"""
    
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    posts = db.query(Post).filter(Post.celebrity_id == celebrity_id).all()
    
    total_posts = len(posts)
    total_likes = sum(p.likes_count for p in posts)
    total_retweets = sum(p.retweets_count for p in posts)
    avg_sentiment = sum(p.sentiment_score for p in posts if p.sentiment_score) / total_posts if total_posts > 0 else 0
    
    return {
        "celebrity_id": celebrity_id,
        "celebrity_name": celebrity.name,
        "total_posts": total_posts,
        "total_likes": total_likes,
        "total_retweets": total_retweets,
        "average_sentiment": round(avg_sentiment, 2),
        "posts_analyzed": sum(1 for p in posts if p.sentiment_score is not None)
    }

import requests
from datetime import datetime
from app.models.database import Post, get_db
from sqlalchemy.orm import Session

def collect_celebrity_posts(celebrity_id: int):
    """Background task to fetch and store tweets for a celebrity"""
    print(f">>> [Task] Collecting tweets for celebrity_id={celebrity_id}")

    # ✅ 打开新的数据库 session
    db: Session = next(get_db())

    # ✅ 查 celebrity
    celebrity = db.query(Celebrity).filter(Celebrity.id == celebrity_id).first()
    if not celebrity:
        print(f">>> [Task] Celebrity id {celebrity_id} not found in DB.")
        return

    username = celebrity.username or "elonmusk"
    print(f">>> [Task] Fetching tweets for @{username}...")

    # ✅ 获取 token
    bearer_token = os.getenv("TWITTER_BEARER_TOKEN") or os.getenv("TWITTER_API_KEY")
    if not bearer_token:
        print(">>> [Task] No Twitter API key or bearer token found.")
        return

    headers = {"Authorization": f"Bearer {bearer_token}"}

    # ✅ 获取 user id
    user_resp = requests.get(
        f"https://api.twitter.com/2/users/by/username/{username}", headers=headers
    ).json()
    if "data" not in user_resp:
        print(">>> [Task] Failed to get user id:", user_resp)
        return

    user_id = user_resp["data"]["id"]

    # ✅ 获取最近推文
    tweets_url = (
        f"https://api.twitter.com/2/users/{user_id}/tweets"
        "?max_results=10&tweet.fields=public_metrics,created_at"
    )
    tweets_resp = requests.get(tweets_url, headers=headers).json()
    tweets = tweets_resp.get("data", [])

    if not tweets:
        print(">>> [Task] No tweets found:", tweets_resp)
        return

    print(f">>> [Task] Retrieved {len(tweets)} tweets")

    # ✅ 写入数据库
    for t in tweets:
        post_exists = db.query(Post).filter(Post.post_id == t["id"]).first()
        if post_exists:
            continue  # 避免重复存

        post = Post(
            celebrity_id=celebrity_id,
            post_id=t["id"],
            platform="twitter",
            content=t.get("text"),
            posted_at=datetime.fromisoformat(t["created_at"].replace("Z", "+00:00")),
            likes_count=t["public_metrics"]["like_count"],
            retweets_count=t["public_metrics"]["retweet_count"],
            replies_count=t["public_metrics"]["reply_count"],
            url=f"https://twitter.com/{username}/status/{t['id']}",
            sentiment_score=None,
            created_at=datetime.utcnow(),
        )
        db.add(post)
    db.commit()
    db.close()

    print(f">>> [Task] Tweets saved for @{username}")
