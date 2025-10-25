from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
from loguru import logger

from app.api import celebrities, posts, analysis, timeline
from app.models.database import engine, Base
from app.utils.config import settings

# Create database tables
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info("Starting Celebrity Posts Analyzer API")
    yield
    logger.info("Shutting down Celebrity Posts Analyzer API")

app = FastAPI(
    title="Celebrity Posts Analyzer",
    description="API for collecting and analyzing celebrity social media posts",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(celebrities.router, prefix="/api/celebrities", tags=["celebrities"])
app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])
app.include_router(timeline.router, prefix="/api/timeline", tags=["timeline"])

@app.get("/")
async def root():
    return {
        "message": "Celebrity Posts Analyzer API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
