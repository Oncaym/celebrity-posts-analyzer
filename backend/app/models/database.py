from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, JSON, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

from app.utils.config import settings

# SQLite needs special configuration
if settings.DATABASE_URL.startswith('sqlite'):
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Celebrity(Base):
    __tablename__ = "celebrities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    username = Column(String(255), unique=True, nullable=False, index=True)
    platform = Column(String(50), nullable=False)  # twitter, instagram, etc.
    profile_url = Column(String(500))
    bio = Column(Text)
    followers_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    posts = relationship("Post", back_populates="celebrity")
    analyses = relationship("Analysis", back_populates="celebrity")

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    celebrity_id = Column(Integer, ForeignKey("celebrities.id"), nullable=False)
    post_id = Column(String(255), unique=True, nullable=False, index=True)
    platform = Column(String(50), nullable=False)
    content = Column(Text)
    posted_at = Column(DateTime, nullable=False, index=True)
    likes_count = Column(Integer, default=0)
    retweets_count = Column(Integer, default=0)
    replies_count = Column(Integer, default=0)
    url = Column(String(500))
    media_urls = Column(JSON)  # List of image/video URLs
    hashtags = Column(JSON)  # List of hashtags
    mentions = Column(JSON)  # List of mentioned users
    sentiment_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    celebrity = relationship("Celebrity", back_populates="posts")
    statements = relationship("Statement", back_populates="post")

class Statement(Base):
    __tablename__ = "statements"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(100))  # theme/topic category
    confidence_score = Column(Float)
    extracted_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    post = relationship("Post", back_populates="statements")

class Analysis(Base):
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    celebrity_id = Column(Integer, ForeignKey("celebrities.id"), nullable=False)
    analysis_type = Column(String(50))  # statement_frequency, sentiment_trend, etc.
    time_period_start = Column(DateTime)
    time_period_end = Column(DateTime)
    results = Column(JSON)  # Store analysis results as JSON
    insights = Column(Text)  # AI-generated insights
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    celebrity = relationship("Celebrity", back_populates="analyses")

class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    event_date = Column(DateTime, nullable=False, index=True)
    source = Column(String(255))
    category = Column(String(100))
    url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
