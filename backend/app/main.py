import logging
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.database import get_db

# Initialize logger for the application initialization phase
logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    App lifespan context manager to handle startup and shutdown sequences.
    """
    # Startup tasks
    setup_logging()
    logger.info("Initializing IntelliHR Backend Application...")
    logger.info(f"Loaded Allowed CORS Origins: {settings.ALLOWED_HOSTS}")
    
    # Seed default accounts if database is empty
    from app.database import SessionLocal
    from app.modules.auth.infrastructure.db_models import User
    from app.core.security import hash_password
    db = SessionLocal()
    try:
        from sqlalchemy import select
        stmt = select(User).where(User.email == "admin@intellihr.com")
        existing_admin = db.execute(stmt).scalar_one_or_none()
        if not existing_admin:
            logger.info("Seeding default admin and hr user accounts...")
            admin = User(
                email="admin@intellihr.com",
                first_name="Admin",
                last_name="User",
                hashed_password=hash_password("admin_secure_2026"),
                role="ADMIN"
            )
            hr = User(
                email="hr@intellihr.com",
                first_name="HR",
                last_name="Manager",
                hashed_password=hash_password("hr_secure_2026"),
                role="HR_MANAGER"
            )
            db.add(admin)
            db.add(hr)
            db.commit()
            logger.info("Default user accounts seeded: admin@intellihr.com / hr@intellihr.com")
    except Exception as e:
        logger.error("Failed to seed default accounts", exc_info=e)
    finally:
        db.close()

    yield

    # Shutdown tasks
    logger.info("Shutting down IntelliHR Backend Application...")


app = FastAPI(
    title="IntelliHR API",
    description="Enterprise API Core for TalentPulse AI / IntelliHR platform",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register application exceptions
register_exception_handlers(app)

# Register Module Routers
from app.modules.employee.api.routes import router as employee_router
from app.modules.auth.api.routes import router as auth_router
from app.modules.analytics.api.routes import router as analytics_router

app.include_router(employee_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")




@app.get("/", status_code=status.HTTP_200_OK)
@app.get("/api/v1", status_code=status.HTTP_200_OK)
def read_root():
    """
    Root entrypoint returning basic application metadata.
    """
    return {
        "name": "IntelliHR Core API",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "status": "online"
    }


@app.get("/health", status_code=status.HTTP_200_OK)
@app.get("/api/v1/health", status_code=status.HTTP_200_OK)
def health_check(db: Session = Depends(get_db)):
    """
    Service health check endpoint. Evaluates both the application layer
    and the connection status of the PostgreSQL database.
    """
    try:
        # Run a simple query to verify database link
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as db_err:
        logger.error("Database connection check failed", exc_info=db_err)
        db_status = "disconnected"
        return {
            "status": "unhealthy",
            "database": db_status,
            "error": "Database handshake failed"
        }

    return {
        "status": "healthy",
        "database": db_status
    }
