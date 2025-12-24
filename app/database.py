from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Database URL - using SQLite for simplicity, can be changed to PostgreSQL/MySQL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./subscription_saas.db")

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    # Disable connection pooling for SQLite to avoid schema cache issues
    pool_pre_ping=True if "sqlite" not in DATABASE_URL else False
)

# Force SQLAlchemy to refresh table metadata on each connection (for SQLite)
if "sqlite" in DATABASE_URL:
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        """Set SQLite pragmas to ensure schema is always fresh"""
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    # Import all models to ensure they're registered with Base
    from app.models import customer, user, product, subscription  # noqa
    Base.metadata.create_all(bind=engine)
    
def refresh_metadata():
    """Refresh SQLAlchemy metadata to pick up schema changes"""
    Base.metadata.reflect(bind=engine)

