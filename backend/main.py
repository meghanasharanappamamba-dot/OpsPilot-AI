from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from database import engine
from auth import router as auth_router
from categories import router as category_router
from incidents import router as incident_router
from analytics import router as analytics_router

app = FastAPI(
    title="OpsPilot AI",
    description="Intelligent IT Incident Management Platform",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(category_router)
app.include_router(incident_router)
app.include_router(analytics_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to OpsPilot AI",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/db")
def database_health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "PostgreSQL",
            "connection": "successful"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )