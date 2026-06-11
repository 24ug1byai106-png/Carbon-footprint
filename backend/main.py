import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from utils.config import settings

# Import database session & base models
from models.database import engine
from models.database_models import Base

# Import routers
from routers import calculator, recommendations, summary

# Initialize SQLite database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Carbon Footprint Awareness Platform API",
    description="Backend API powering the Carbon Footprint tracker, AI recommendation engine, and sustainability dashboards.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to specific frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(calculator.router)
app.include_router(recommendations.router)
app.include_router(summary.router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "app": "Carbon Footprint Awareness Platform API",
        "version": "1.0.0",
        "documentation": "/docs"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
