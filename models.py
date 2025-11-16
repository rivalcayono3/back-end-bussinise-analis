from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class BusinessAnalysisSession(Base):
    __tablename__ = "business_analysis_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True, nullable=False)
    business_idea = Column(Text, nullable=False)
    business_overview = Column(Text)
    market_research = Column(Text)
    launch_strategy = Column(Text)
    funding_advice = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    full_report = Column(JSON)  # Store the complete analysis as JSON


# Database setup
DATABASE_URL = f"sqlite:///./business_analysis.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)