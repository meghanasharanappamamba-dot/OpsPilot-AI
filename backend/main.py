from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from database import engine
from auth import router as auth_router
from categories import router as category_router
from incidents import router as incident_router
from analytics import router as analytics_router
from fastapi.middleware.cors import CORSMiddleware
from ml_routes import router as ml_router

app = FastAPI(
    title="OpsPilot AI",
    description="Intelligent IT Incident Management Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"]
)

app.include_router(auth_router)
app.include_router(category_router)
app.include_router(incident_router)
app.include_router(analytics_router)
app.include_router(ml_router)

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