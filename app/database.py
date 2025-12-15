from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import os

DATABASE_URL = "sqlite:///./data/doceval.db"

# Ensure data directory exists
os.makedirs("./data", exist_ok=True)

Base = declarative_base()

class Evaluation(Base):
    __tablename__ = "evaluations"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    parser_id = Column(String)
    processing_time = Column(Float)
    quality_score = Column(Integer)
    reasoning = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def save_evaluation(filename, parser_id, proc_time, score, reasoning):
    session = SessionLocal()
    try:
        db_obj = Evaluation(
            filename=filename,
            parser_id=parser_id,
            processing_time=proc_time,
            quality_score=score,
            reasoning=reasoning
        )
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj
    finally:
        session.close()

def get_history(limit=50):
    session = SessionLocal()
    try:
        return session.query(Evaluation).order_by(Evaluation.created_at.desc()).limit(limit).all()
    finally:
        session.close()
