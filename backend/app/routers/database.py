from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from ..database import get_db, engine
from ..utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.get("/health")
def database_health(db: Session = Depends(get_db)):
    try:
        # Check connection
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "sqlite",
            "message": "Database connection successful"
        }
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        raise HTTPException(status_code=500, detail="Database connection failed")

@router.get("/tables")
def database_tables(db: Session = Depends(get_db)):
    try:
        # SQLite specific query
        result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result.fetchall()]
        return tables
    except Exception as e:
        logger.error(f"Failed to fetch tables: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch tables")
