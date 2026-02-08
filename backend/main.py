from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import traceback
import logging
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Handle imports based on execution context
import sys
import os
from pathlib import Path

# Add the backend directory to the path to ensure imports work
backend_dir = Path(__file__).parent.absolute()
sys.path.insert(0, str(backend_dir))

try:
    # Try absolute imports first (when running as a module from project root or directly)
    from api.v1.auth import router as auth_router
    from api.v1.tasks import router as tasks_router
    from src.api.chat_router import router as chat_router  # Import chat router for Todo AI Chatbot
    from config import settings
    from integration import register_integration_endpoints
except ImportError:
    try:
        # Try relative imports (when running as a module from project root)
        from .api.v1.auth import router as auth_router
        from .api.v1.tasks import router as tasks_router
        from .src.api.chat_router import router as chat_router  # Import chat router for Todo AI Chatbot
        from .config import settings
        from .integration import register_integration_endpoints
    except ImportError:
        # If both fail, try importing as a package
        try:
            from .api.v1.auth import router as auth_router
            from .api.v1.tasks import router as tasks_router
            from .src.api.chat_router import router as chat_router  # Import chat router for Todo AI Chatbot
            from .config import settings
            from .integration import register_integration_endpoints
        except ImportError:
            # Last resort: direct import
            from backend.api.v1.auth import router as auth_router
            from backend.api.v1.tasks import router as tasks_router
            from backend.src.api.chat_router import router as chat_router  # Import chat router for Todo AI Chatbot
            from backend.config import settings
            from backend.integration import register_integration_endpoints


# Set up rate limiter
limiter = Limiter(key_func=get_remote_address)
logger.info("Rate limiter initialized")

# Create database tables on startup - import here to avoid conflicts
def create_db_and_tables():
    from database.db import engine
    from models.task import User, Task  # Import models to register them
    from models.conversation import Conversation  # Import new models
    from models.message import Message  # Import new models
    from sqlmodel import SQLModel
    SQLModel.metadata.create_all(bind=engine)
    logger.info("Database tables created/check if they exist.")

app = FastAPI(title=settings.PROJECT_NAME)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handlers
@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request, exc):
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail if hasattr(exc, 'detail') else "An error occurred",
            "code": f"HTTP_{exc.status_code}",
            "timestamp": str(exc.headers.get('date', '')),
            "path": str(request.url.path)
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    logger.error(f"Validation Error: {exc}")
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation error",
            "code": "VALIDATION_ERROR",
            "details": exc.errors(),
            "timestamp": "",
            "path": str(request.url.path)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"General Exception: {str(exc)}\n{traceback.format_exc()}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "code": "INTERNAL_ERROR",
            "timestamp": "",
            "path": str(request.url.path)
        }
    )


# Include API routers
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(tasks_router, prefix=settings.API_V1_STR)
app.include_router(chat_router, prefix=settings.API_V1_STR)  # Include chat router for Todo AI Chatbot

# Register integration endpoints with agents and skills
register_integration_endpoints(app)


@app.get("/")
def read_root():
    return {"message": "Secure Todo API Backend", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "todo-backend"}