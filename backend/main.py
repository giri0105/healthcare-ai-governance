"""
Main FastAPI Application for Healthcare AI Governance Platform
Handles AI governance, multi-agent analysis, and decision intelligence
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from prometheus_client import make_asgi_app
import uvicorn

from app.core.config import settings
from app.core.database import init_db

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management for the application"""
    logger.info("Starting Healthcare AI Governance Platform...")
    
    # Initialize database
    try:
        await init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.warning(f"Database initialization skipped: {e}")
    
    yield
    
    # Cleanup
    logger.info("Shutting down application...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Cloud-Native Responsible Generative AI Governance Platform",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add GZip middleware for response compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Include routers
from app.routers import policies, notifications, chatbot_gemini, doctor

app.include_router(policies.router, prefix="/api/policies", tags=["Policies"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["Notifications"])
app.include_router(chatbot_gemini.router, prefix="/api/chatbot", tags=["Chatbot"])
app.include_router(doctor.router, prefix="/api/doctor", tags=["Doctor"])

# Additional routers (commented out until dependencies are installed)
#app.include_router(decisions.router, prefix="/api/decisions", tags=["Decisions"])
#app.include_router(audits.router, prefix="/api/audits", tags=["Audits"])
#app.include_router(governance.router, prefix="/api/governance", tags=["Governance"])
#app.include_router(review.router, prefix="/api/review", tags=["Human Review"])

# Metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Healthcare AI Governance Platform API",
        "version": settings.APP_VERSION,
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


# WebSocket endpoint (commented out until websocket dependencies are installed)
# @app.websocket("/ws/chat/{client_id}")
# async def websocket_chat(websocket: WebSocket, client_id: str):
#     """WebSocket endpoint for real-time chatbot interactions"""
#     pass


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
