import logging
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base, engine, get_db
from app.models import User
from app.security import hash_password

# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    App lifespan context manager to handle startup and shutdown sequences.
    Creates tables and seeds default users.
    """
    logger.info("Initializing IntelliHR Backend Application...")
    
    # Automatically bootstrap tables on startup
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema initialized successfully.")
    except Exception as db_init_err:
        logger.critical("Failed to initialize database tables", exc_info=db_init_err)

    # Seed default accounts
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        admin_email = "admin@intellihr.com"
        existing_admin = db.query(User).filter(User.email == admin_email).first()
        if not existing_admin:
            logger.info("Seeding default admin and hr user accounts...")
            admin = User(
                email=admin_email,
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
            logger.info("Default user accounts seeded successfully: admin@intellihr.com / hr@intellihr.com")
    except Exception as seed_err:
        logger.error("Failed to seed default accounts", exc_info=seed_err)
    finally:
        db.close()

    yield
    logger.info("Shutting down IntelliHR Backend Application...")


app = FastAPI(
    title="IntelliHR API",
    description="TalentPulse AI / IntelliHR platform core API",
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

# Register routes
from app.routes.auth import router as auth_router
from app.routes.employees import router as employee_router
from app.routes.analytics import router as analytics_router

app.include_router(auth_router, prefix="/api/v1")
app.include_router(employee_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")


@app.get("/", status_code=status.HTTP_200_OK)
@app.get("/api/v1", status_code=status.HTTP_200_OK)
def read_root():
    """Root entrypoint returning basic application metadata."""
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
