from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.connection import engine, Base
from api.auth import router as auth_router
from api.resume import router as resume_router
from api.job import router as job_router
from api.analysis import router as analysis_router
from api.report import router as report_router

# Create database tables automatically for early stage local SQLite development
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Interview Coach Backend",
    description="Multi-Agent application for Resume Parsing and ATS analysis",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this in production to Vite dashboard port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers under v1 prefix
app.include_router(auth_router, prefix="/api/v1")
app.include_router(resume_router, prefix="/api/v1")
app.include_router(job_router, prefix="/api/v1")
app.include_router(analysis_router, prefix="/api/v1")
app.include_router(report_router, prefix="/api/v1")

@app.get("/api/v1/health", tags=["system"])
def health_check():
    return {
        "status": "healthy",
        "service": "AI Interview Coach API",
        "database": "online"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
