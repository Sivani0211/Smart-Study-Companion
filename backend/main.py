
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from database import engine, Base

# Database models
from models.user import User
from models.study_progress import StudyProgress

# Authentication router
from auth import router as auth_router

# Study module routers
from study.routers.pdf_router import router as pdf_router
from study.routers.notes_router import router as notes_router
from study.routers.quiz_router import router as quiz_router
from study.routers.rag_router import router as rag_router
from study.routers.timetable_router import router as timetable_router
from study.routers.progress_router import router as progress_router
from study.routers.analytics_router import router as analytics_router

# Agentic AI Study Assistant
from agents.study_agent.agent_router import router as study_agent_router

# Agentic AI Career Assistant
from agents.career_agent.agent_router import router as career_agent_router

# Agentic AI Education Pathway and College Guidance Agent
from agents.education_agent.agent_router import router as education_agent_router

# Supervisor-Based Multi-Agent AI System
from agents.supervisor_agent.agent_router import router as supervisor_agent_router

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI application
app = FastAPI(
    title="Smart Study Companion",
    description="AI-powered student assistance application using Agentic AI",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://smart-study-companion-snowy-seven.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication
app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)

# PDF upload
app.include_router(
    pdf_router,
    prefix="/study",
    tags=["Study Assistant"]
)

# Study notes
app.include_router(
    notes_router,
    prefix="/study",
    tags=["Study Notes"]
)

# MCQ quiz
app.include_router(
    quiz_router,
    prefix="/study",
    tags=["MCQ Quiz"]
)

# RAG question answering
app.include_router(
    rag_router,
    prefix="/study",
    tags=["RAG - Document Q&A"]
)

# AI study timetable
app.include_router(
    timetable_router,
    prefix="/study",
    tags=["Study Timetable"]
)

# Study progress tracking
app.include_router(
    progress_router,
    prefix="/study",
    tags=["Study Progress"]
)

# Study analytics
app.include_router(
    analytics_router,
    prefix="/study",
    tags=["Study Analytics"]
)

# Agentic AI Study Assistant
app.include_router(
    study_agent_router,
    prefix="/study",
    tags=["Agentic AI Study Assistant"]
)

# Agentic AI Career Assistant
app.include_router(
    career_agent_router
)

# Agentic AI Education Pathway and College Guidance Agent
app.include_router(
    education_agent_router
)

# Supervisor-Based Multi-Agent AI System
app.include_router(
    supervisor_agent_router
)

# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Study Companion!",
        "status": "Backend is running successfully"
    }

# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

# Database connection test
@app.get("/database-test")
def database_test():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "PostgreSQL connected successfully!"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
