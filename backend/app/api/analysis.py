from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime

from app.models.database import get_db, Analysis, Celebrity, Post
from app.services.replicate_service import replicate_service

router = APIRouter()

class AnalysisRequest(BaseModel):
    celebrity_id: int
    analysis_type: str  # "statement_frequency", "sentiment_trend", "theme_analysis"
    start_date: datetime | None = None
    end_date: datetime | None = None

class AnalysisResponse(BaseModel):
    id: int
    celebrity_id: int
    analysis_type: str
    time_period_start: datetime | None
    time_period_end: datetime | None
    results: dict
    insights: str | None
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/", response_model=AnalysisResponse)
async def create_analysis(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Trigger a new analysis for a celebrity"""
    
    celebrity = db.query(Celebrity).filter(Celebrity.id == request.celebrity_id).first()
    if not celebrity:
        raise HTTPException(status_code=404, detail="Celebrity not found")
    
    # Get posts for analysis
    query = db.query(Post).filter(Post.celebrity_id == request.celebrity_id)
    
    if request.start_date:
        query = query.filter(Post.posted_at >= request.start_date)
    if request.end_date:
        query = query.filter(Post.posted_at <= request.end_date)
    
    posts = query.all()
    
    if not posts:
        raise HTTPException(status_code=400, detail="No posts found for analysis period")
    
    # Perform analysis based on type
    if request.analysis_type == "statement_frequency":
        results = await analyze_statement_frequency(posts)
    elif request.analysis_type == "sentiment_trend":
        results = await analyze_sentiment_trend(posts)
    elif request.analysis_type == "theme_analysis":
        results = await analyze_themes(posts)
    else:
        raise HTTPException(status_code=400, detail="Invalid analysis type")
    
    # Generate insights using Replicate
    insights = await replicate_service.generate_insights(results)
    
    # Save analysis
    analysis = Analysis(
        celebrity_id=request.celebrity_id,
        analysis_type=request.analysis_type,
        time_period_start=request.start_date,
        time_period_end=request.end_date,
        results=results,
        insights=insights
    )
    
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    
    return analysis

@router.get("/{celebrity_id}", response_model=List[AnalysisResponse])
async def get_celebrity_analyses(
    celebrity_id: int,
    analysis_type: str | None = None,
    db: Session = Depends(get_db)
):
    """Get all analyses for a celebrity"""
    
    query = db.query(Analysis).filter(Analysis.celebrity_id == celebrity_id)
    
    if analysis_type:
        query = query.filter(Analysis.analysis_type == analysis_type)
    
    analyses = query.order_by(Analysis.created_at.desc()).all()
    return analyses

@router.get("/result/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis_result(analysis_id: int, db: Session = Depends(get_db)):
    """Get a specific analysis result"""
    
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return analysis

async def analyze_statement_frequency(posts: List[Post]) -> dict:
    """Analyze frequency of statements across posts"""
    post_contents = [p.content for p in posts if p.content]
    
    if not post_contents:
        return {"recurring_themes": [], "common_statements": [], "patterns": ""}
    
    result = await replicate_service.extract_recurring_statements(post_contents)
    
    return {
        "total_posts_analyzed": len(post_contents),
        "recurring_themes": result.get("recurring_themes", []),
        "common_statements": result.get("common_statements", []),
        "patterns": result.get("patterns", "")
    }

async def analyze_sentiment_trend(posts: List[Post]) -> dict:
    """Analyze sentiment trends over time"""
    sentiments_by_date = {}
    
    for post in posts:
        if post.sentiment_score is not None:
            date_key = post.posted_at.strftime("%Y-%m-%d")
            if date_key not in sentiments_by_date:
                sentiments_by_date[date_key] = []
            sentiments_by_date[date_key].append(post.sentiment_score)
    
    trend_data = []
    for date, scores in sorted(sentiments_by_date.items()):
        avg_sentiment = sum(scores) / len(scores)
        trend_data.append({
            "date": date,
            "average_sentiment": round(avg_sentiment, 2),
            "post_count": len(scores)
        })
    
    return {
        "sentiment_trend": trend_data,
        "overall_average": round(sum(p.sentiment_score for p in posts if p.sentiment_score) / len([p for p in posts if p.sentiment_score]), 2) if posts else 0
    }

async def analyze_themes(posts: List[Post]) -> dict:
    """Analyze main themes across posts"""
    post_contents = [p.content for p in posts if p.content][:50]  # Limit for performance
    
    if not post_contents:
        return {"themes": [], "theme_distribution": {}}
    
    # Use Replicate to extract themes from sample posts
    themes_data = {}
    for content in post_contents:
        analysis = await replicate_service.analyze_post_content(content)
        for theme in analysis.get("themes", []):
            themes_data[theme] = themes_data.get(theme, 0) + 1
    
    sorted_themes = sorted(themes_data.items(), key=lambda x: x[1], reverse=True)
    
    return {
        "themes": [{"theme": t[0], "count": t[1]} for t in sorted_themes],
        "total_posts_analyzed": len(post_contents)
    }
